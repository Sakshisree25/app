from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
import jwt
from emergentintegrations.llm.chat import LlmChat, UserMessage


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
JWT_ALGORITHM = os.environ.get('JWT_ALGORITHM', 'HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get('ACCESS_TOKEN_EXPIRE_MINUTES', 1440))

# Security
security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user: User


class ChatRequest(BaseModel):
    message: str
    disease_category: str  # general, mental, high_alert


class ChatResponse(BaseModel):
    response: str
    category: str


class EmergencyHelpline(BaseModel):
    category: str
    name: str
    number: str
    description: str


# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    
    if isinstance(user.get('created_at'), str):
        user['created_at'] = datetime.fromisoformat(user['created_at'])
    
    return User(**user)


# Routes
@api_router.get("/")
async def root():
    return {"message": "Health Chatbot API"}


@api_router.post("/auth/signup", response_model=Token)
async def signup(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    # Create new user
    user_dict = user_data.model_dump(exclude={'password'})
    user = User(**user_dict)
    
    # Hash password and store
    hashed_password = hash_password(user_data.password)
    doc = user.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['hashed_password'] = hashed_password
    
    await db.users.insert_one(doc)
    
    # Create access token
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(access_token=access_token, token_type="bearer", user=user)


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": credentials.email})
    if not user_doc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    
    # Verify password
    if not verify_password(credentials.password, user_doc['hashed_password']):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    
    # Convert datetime
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    user = User(**{k: v for k, v in user_doc.items() if k != 'hashed_password'})
    
    # Create access token
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(access_token=access_token, token_type="bearer", user=user)


@api_router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: User = Depends(get_current_user)):
    # System prompts based on disease category
    system_prompts = {
        "general": "You are a helpful and friendly health assistant specializing in general health issues like fever, cold, flu, headaches, and minor ailments. Provide caring, practical advice, home remedies, and when to seek professional help. Keep responses concise and reassuring.",
        "mental": "You are a compassionate mental health support assistant. Provide empathetic, supportive responses for mental health concerns like depression, anxiety, stress, and emotional wellbeing. Always encourage professional help when needed and provide emotional support. Be gentle and understanding.",
        "high_alert": "You are a serious health assistant for critical medical conditions. For symptoms related to heart attack, stroke, cancer, or other life-threatening conditions, ALWAYS advise immediate medical attention. Provide clear, direct guidance and emergency steps. Do not diagnose - emphasize the importance of professional medical care urgently."
    }
    
    system_message = system_prompts.get(request.disease_category, system_prompts["general"])
    
    try:
        # Initialize chat with GPT-5
        chat = LlmChat(
            api_key=os.environ.get('EMERGENT_LLM_KEY'),
            session_id=f"health_chat_{current_user.id}_{uuid.uuid4()}",
            system_message=system_message
        ).with_model("openai", "gpt-5")
        
        # Create user message
        user_message = UserMessage(text=request.message)
        
        # Get response from GPT-5
        response = await chat.send_message(user_message)
        
        return ChatResponse(response=response, category=request.disease_category)
    
    except Exception as e:
        logging.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to process chat request")


@api_router.get("/emergency-helplines", response_model=List[EmergencyHelpline])
async def get_emergency_helplines():
    helplines = [
        EmergencyHelpline(
            category="general",
            name="National Health Helpline",
            number="104",
            description="24x7 Health helpline for general health queries"
        ),
        EmergencyHelpline(
            category="general",
            name="Ambulance Service",
            number="102",
            description="Emergency ambulance service"
        ),
        EmergencyHelpline(
            category="mental",
            name="Vandrevala Foundation",
            number="1860-2662-345",
            description="24x7 mental health support and counseling"
        ),
        EmergencyHelpline(
            category="mental",
            name="AASRA",
            number="9820466726",
            description="Emotional support helpline"
        ),
        EmergencyHelpline(
            category="mental",
            name="iCall Helpline",
            number="9152987821",
            description="Psychosocial helpline (Mon-Sat, 8am-10pm)"
        ),
        EmergencyHelpline(
            category="high_alert",
            name="Emergency Services",
            number="112",
            description="National emergency number for all emergencies"
        ),
        EmergencyHelpline(
            category="high_alert",
            name="Ambulance (Emergency)",
            number="108",
            description="Emergency ambulance service"
        ),
        EmergencyHelpline(
            category="high_alert",
            name="Apollo Hospital Emergency",
            number="1066",
            description="Apollo hospital emergency helpline"
        )
    ]
    return helplines


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()