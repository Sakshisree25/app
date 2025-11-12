import { useState, useEffect, useRef } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";
import { toast } from "sonner";
import { Heart, Brain, AlertTriangle, MessageCircle, Send, Phone, ArrowLeft, LogOut, User } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Header = ({ user, onAuthClick, onLogout }) => (
  <header data-testid="site-header" className="site-header">
    <div className="header-container">
      <div className="logo-section">
        <MessageCircle className="logo-icon" />
        <span className="logo-text">MingleMind</span>
      </div>
      <div className="header-actions">
        {user ? (
          <div className="user-section">
            <span data-testid="header-user-name" className="user-name">
              <User className="w-4 h-4" />
              {user.name}
            </span>
            <Button 
              data-testid="header-logout-btn"
              onClick={onLogout} 
              variant="outline" 
              className="logout-btn"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>
        ) : (
          <Button 
            data-testid="header-login-btn"
            onClick={onAuthClick}
            className="login-btn"
          >
            <User className="w-4 h-4 mr-2" />
            Login / Sign Up
          </Button>
        )}
      </div>
    </div>
  </header>
);

const CategoryCard = ({ icon: Icon, title, description, color, gradient, onClick, testId, imageUrl }) => (
  <Card 
    data-testid={testId}
    className={`group cursor-pointer backdrop-blur-lg bg-white/90 border-2 transition-all duration-300 hover:scale-105 hover:shadow-2xl ${color} overflow-hidden`}
    onClick={onClick}
  >
    <div className="category-image-wrapper">
      <img src={imageUrl} alt={title} className="category-image" />
    </div>
    <CardHeader className="text-center">
      <div className={`mx-auto w-20 h-20 rounded-full ${gradient} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-300`}>
        <Icon className="w-10 h-10 text-white" />
      </div>
      <CardTitle className="text-2xl font-bold">{title}</CardTitle>
      <CardDescription className="text-base mt-2">{description}</CardDescription>
    </CardHeader>
  </Card>
);

const LandingPage = ({ onCategorySelect, onAuthClick, user }) => {
  const categories = [
    {
      id: "general",
      icon: Heart,
      title: "General Health",
      description: "Fever, Cold, Flu & Common Ailments",
      color: "border-sky-300 hover:border-sky-500",
      gradient: "bg-gradient-to-br from-sky-400 to-blue-500",
      testId: "category-general",
      imageUrl: "https://images.unsplash.com/photo-1584652297942-bfac021933b1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1NzZ8MHwxfHNlYXJjaHwyfHx3ZWxsbmVzcyUyMGZldmVyfGVufDB8fHx8MTc2MjkyMjI5OXww&ixlib=rb-4.1.0&q=85"
    },
    {
      id: "mental",
      icon: Brain,
      title: "Mental Wellbeing",
      description: "Depression, Anxiety & Emotional Support",
      color: "border-purple-300 hover:border-purple-500",
      gradient: "bg-gradient-to-br from-purple-400 to-pink-500",
      testId: "category-mental",
      imageUrl: "https://images.pexels.com/photos/32169145/pexels-photo-32169145.jpeg"
    },
    {
      id: "high_alert",
      icon: AlertTriangle,
      title: "Critical Care",
      description: "Heart Attack, Stroke & Emergencies",
      color: "border-red-300 hover:border-red-500",
      gradient: "bg-gradient-to-br from-red-400 to-orange-500",
      testId: "category-high-alert",
      imageUrl: "https://images.unsplash.com/photo-1758219944702-29211c7afc24?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Njl8MHwxfHNlYXJjaHw0fHxlbWVyZ2VuY3klMjBtZWRpY2FsfGVufDB8fHx8MTc2MjkyMjMxMXww&ixlib=rb-4.1.0&q=85"
    }
  ];

  return (
    <div className="landing-page">
      <div className="landing-hero">
        <div className="hero-overlay"></div>
        <img 
          src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDF8MHwxfHNlYXJjaHwxfHxoZWFsdGhjYXJlJTIwdGVjaG5vbG9neXxlbnwwfHx8fDE3NjI5MjIyOTN8MA&ixlib=rb-4.1.0&q=85"
          alt="Healthcare Background"
          className="hero-bg-image"
        />
        <div className="hero-content">
          <h1 data-testid="main-heading" className="hero-title">MingleMind</h1>
          <p data-testid="hero-description" className="hero-subtitle">Your AI-Powered Health Companion for Every Concern</p>
          <Button 
            data-testid="get-started-btn"
            onClick={onAuthClick}
            size="lg"
            className="hero-cta"
          >
            Get Started
            <MessageCircle className="ml-2 w-5 h-5" />
          </Button>
        </div>
      </div>

      <div className="categories-section">
        <h2 data-testid="categories-heading" className="section-title">Choose Your Health Category</h2>
        <div className="categories-grid">
          {categories.map((category) => (
            <CategoryCard
              key={category.id}
              {...category}
              onClick={() => onCategorySelect(category.id)}
            />
          ))}
        </div>
      </div>

      <div className="features-section">
        <div className="features-grid">
          <div data-testid="feature-1" className="feature-item">
            <div className="feature-icon">🤖</div>
            <h3 className="feature-title">AI-Powered</h3>
            <p className="feature-description">Advanced GPT-5 technology for accurate health guidance</p>
          </div>
          <div data-testid="feature-2" className="feature-item">
            <div className="feature-icon">🔒</div>
            <h3 className="feature-title">Private & Secure</h3>
            <p className="feature-description">Your health conversations remain confidential</p>
          </div>
          <div data-testid="feature-3" className="feature-item">
            <div className="feature-icon">⚡</div>
            <h3 className="feature-title">Instant Support</h3>
            <p className="feature-description">Get immediate responses 24/7</p>
          </div>
        </div>
      </div>
    </div>
  );
};

const AuthModal = ({ isOpen, onClose, onAuthSuccess }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({ email: "", password: "", name: "" });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const endpoint = isLogin ? "/auth/login" : "/auth/signup";
      const payload = isLogin 
        ? { email: formData.email, password: formData.password }
        : formData;

      const response = await axios.post(`${API}${endpoint}`, payload);
      localStorage.setItem("token", response.data.access_token);
      localStorage.setItem("user", JSON.stringify(response.data.user));
      toast.success(isLogin ? "Welcome back!" : "Account created successfully!");
      onAuthSuccess(response.data.user);
      onClose();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent data-testid="auth-modal" className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle data-testid="auth-modal-title">Welcome to MingleMind</DialogTitle>
          <DialogDescription>Sign in to start your health consultation</DialogDescription>
        </DialogHeader>
        <Tabs value={isLogin ? "login" : "signup"} onValueChange={(v) => setIsLogin(v === "login")}>
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger data-testid="login-tab" value="login">Login</TabsTrigger>
            <TabsTrigger data-testid="signup-tab" value="signup">Sign Up</TabsTrigger>
          </TabsList>
          <TabsContent value="login">
            <form data-testid="login-form" onSubmit={handleSubmit} className="space-y-4 mt-4">
              <div>
                <Label htmlFor="login-email">Email</Label>
                <Input
                  data-testid="login-email"
                  id="login-email"
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  required
                />
              </div>
              <div>
                <Label htmlFor="login-password">Password</Label>
                <Input
                  data-testid="login-password"
                  id="login-password"
                  type="password"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  required
                />
              </div>
              <Button data-testid="login-submit-btn" type="submit" className="w-full" disabled={loading}>
                {loading ? "Signing in..." : "Sign In"}
              </Button>
            </form>
          </TabsContent>
          <TabsContent value="signup">
            <form data-testid="signup-form" onSubmit={handleSubmit} className="space-y-4 mt-4">
              <div>
                <Label htmlFor="signup-name">Name</Label>
                <Input
                  data-testid="signup-name"
                  id="signup-name"
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div>
                <Label htmlFor="signup-email">Email</Label>
                <Input
                  data-testid="signup-email"
                  id="signup-email"
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  required
                />
              </div>
              <div>
                <Label htmlFor="signup-password">Password</Label>
                <Input
                  data-testid="signup-password"
                  id="signup-password"
                  type="password"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  required
                />
              </div>
              <Button data-testid="signup-submit-btn" type="submit" className="w-full" disabled={loading}>
                {loading ? "Creating account..." : "Create Account"}
              </Button>
            </form>
          </TabsContent>
        </Tabs>
      </DialogContent>
    </Dialog>
  );
};

const ChatInterface = ({ category, user, onBack, onLogout }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [helplines, setHelplines] = useState([]);
  const messagesEndRef = useRef(null);

  const categoryInfo = {
    general: { title: "General Health", color: "sky", gradient: "from-sky-400 to-blue-500" },
    mental: { title: "Mental Wellbeing", color: "purple", gradient: "from-purple-400 to-pink-500" },
    high_alert: { title: "Critical Care", color: "red", gradient: "from-red-400 to-orange-500" }
  };

  const info = categoryInfo[category];

  useEffect(() => {
    fetchHelplines();
    // Welcome message
    setMessages([{
      type: "bot",
      content: `Hello ${user.name}! I'm here to help with your ${info.title.toLowerCase()} concerns. How can I assist you today?`
    }]);
  }, [category]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const fetchHelplines = async () => {
    try {
      const response = await axios.get(`${API}/emergency-helplines`);
      setHelplines(response.data.filter(h => h.category === category));
    } catch (error) {
      console.error("Failed to fetch helplines", error);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput("");
    setMessages(prev => [...prev, { type: "user", content: userMessage }]);
    setLoading(true);

    try {
      const token = localStorage.getItem("token");
      const response = await axios.post(
        `${API}/chat`,
        { message: userMessage, disease_category: category },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setMessages(prev => [...prev, { type: "bot", content: response.data.response }]);
    } catch (error) {
      toast.error("Failed to get response. Please try again.");
      setMessages(prev => [...prev, { type: "bot", content: "I apologize, but I'm having trouble responding right now. Please try again." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div data-testid="chat-interface" className="chat-container">
      <div className={`chat-header bg-gradient-to-r ${info.gradient}`}>
        <Button data-testid="back-btn" variant="ghost" size="icon" onClick={onBack} className="text-white hover:bg-white/20">
          <ArrowLeft className="w-5 h-5" />
        </Button>
        <div className="flex-1 text-center">
          <h2 data-testid="chat-category-title" className="text-2xl font-bold text-white">{info.title}</h2>
          <p data-testid="chat-user-name" className="text-white/90 text-sm">Chatting as {user.name}</p>
        </div>
        <Button data-testid="logout-btn" variant="ghost" size="icon" onClick={onLogout} className="text-white hover:bg-white/20">
          <LogOut className="w-5 h-5" />
        </Button>
      </div>

      {helplines.length > 0 && (
        <div data-testid="helplines-section" className="helplines-banner">
          <Phone className="w-5 h-5" />
          <div className="flex-1">
            <p className="font-semibold">Emergency Helplines:</p>
            <div className="flex flex-wrap gap-3 mt-1">
              {helplines.map((helpline, idx) => (
                <span key={idx} data-testid={`helpline-${idx}`} className="text-sm">
                  <strong>{helpline.name}:</strong> {helpline.number}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      <div data-testid="messages-container" className="messages-container">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            data-testid={`message-${msg.type}-${idx}`}
            className={`message ${msg.type === "user" ? "message-user" : "message-bot"}`}
          >
            <div className={msg.type === "user" ? "message-bubble-user" : "message-bubble-bot"}>
              {msg.content}
            </div>
          </div>
        ))}
        {loading && (
          <div data-testid="loading-indicator" className="message message-bot">
            <div className="message-bubble-bot">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div data-testid="chat-input-container" className="chat-input-area">
        <Input
          data-testid="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && handleSend()}
          placeholder="Type your health concern..."
          disabled={loading}
          className="flex-1"
        />
        <Button 
          data-testid="send-btn"
          onClick={handleSend} 
          disabled={loading || !input.trim()}
          size="icon"
          className={`bg-gradient-to-r ${info.gradient} text-white`}
        >
          <Send className="w-5 h-5" />
        </Button>
      </div>
    </div>
  );
};

function App() {
  const [user, setUser] = useState(null);
  const [showAuth, setShowAuth] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    const savedUser = localStorage.getItem("user");
    if (token && savedUser) {
      setUser(JSON.parse(savedUser));
    }
  }, []);

  const handleCategorySelect = (category) => {
    if (!user) {
      setShowAuth(true);
      setTimeout(() => setSelectedCategory(category), 100);
    } else {
      setSelectedCategory(category);
    }
  };

  const handleAuthSuccess = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
    setSelectedCategory(null);
    toast.success("Logged out successfully");
  };

  const handleBack = () => {
    setSelectedCategory(null);
  };

  return (
    <div className="App">
      <BrowserRouter>
        {!selectedCategory && <Header user={user} onAuthClick={() => setShowAuth(true)} onLogout={handleLogout} />}
        <Routes>
          <Route
            path="/"
            element={
              selectedCategory && user ? (
                <ChatInterface
                  category={selectedCategory}
                  user={user}
                  onBack={handleBack}
                  onLogout={handleLogout}
                />
              ) : (
                <LandingPage
                  onCategorySelect={handleCategorySelect}
                  onAuthClick={() => setShowAuth(true)}
                  user={user}
                />
              )
            }
          />
        </Routes>
      </BrowserRouter>

      <AuthModal
        isOpen={showAuth}
        onClose={() => setShowAuth(false)}
        onAuthSuccess={handleAuthSuccess}
      />
    </div>
  );
}

export default App;