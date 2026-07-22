# SANO Frontend - Complete Product Website

Professional, modern React frontend for SANO (Sentience-Aware Neural Orchestrator) with beautiful burgundy theme, authentication, and integrated chat functionality.

## 🎨 Design Features

### **Beautiful Branding**
- Custom neural network SVG logo with gradient
- Bright burgundy color palette (#d9438b primary)
- Glassmorphism UI effects
- Smooth animations and transitions

### **Complete Pages**

1. **Splash Screen** - Animated loading screen with 4-second timer
2. **Login Page** - Sign in with email/password + OAuth options
3. **Signup Page** - Create account with Google, GitHub, Microsoft
4. **Home/Marketing Page** - Complete product showcase with:
   - Hero section with neural network visualization
   - Feature highlights (6 key features)
   - Chat demo section
   - Statistics showcase
   - Pricing table
   - Call-to-action sections
5. **Chat Interface** - Full-featured chat with session management
6. **Dashboard** - Analytics and metrics display

### **Chat Integration**
- Floating chat widget accessible from anywhere
- Embedded chat on home page
- Full-featured chat page with sidebar
- Message persistence and history

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Start development server
npm run dev
```

Visit `http://localhost:3000`

## 📁 Project Structure

```
src/
├── components/
│   ├── Navbar.tsx           # Navigation header
│   ├── Logo.tsx             # Custom SANO logo
│   ├── ChatInterface.tsx     # Chat UI component
│   ├── ChatWidget.tsx        # Floating chat widget
│   └── Sidebar.tsx           # Chat session sidebar
├── pages/
│   ├── Home.tsx             # Marketing/landing page
│   ├── Login.tsx            # Authentication
│   ├── Signup.tsx           # Registration
│   ├── Splash.tsx           # Loading screen
│   ├── Chat.tsx             # Chat interface
│   └── Dashboard.tsx        # Analytics
├── api/
│   ├── client.ts            # Axios configuration
│   └── services.ts          # API endpoints
├── store/
│   └── useAppStore.ts       # Zustand state management
├── types/
│   └── index.ts             # TypeScript definitions
├── App.tsx                  # Main app component
├── main.tsx                 # Entry point
└── index.css                # Global styles
```

## 🎯 Key Features

### Authentication
- Email/Password login and signup
- Social OAuth (Google, GitHub, Microsoft)
- Terms acceptance
- Remember me functionality
- Forgot password link

### Chat System
- Real-time messaging
- Session management (create, view, delete)
- Message history
- Floating widget for easy access
- Responsive chat interface

### Marketing Site
- Hero section with neural visualization
- Feature showcase (6 compelling features)
- Live chat demo
- Statistics display
- Pricing table with 3 tiers
- Social proof section
- Complete footer with links

### UI/UX
- Responsive design (mobile-first)
- Dark mode ready
- Accessibility compliant
- Smooth animations
- Loading states
- Error handling

## 🛠️ Configuration

### Environment Variables
```
VITE_API_URL=http://localhost:8000
```

### Tailwind Theme
The burgundy color palette is fully customized in `tailwind.config.js`:
- Primary: `#d9438b`
- Dark: `#c41f6e`
- Light: `#f6cfe0`

## 🎨 Custom Styles

Global components defined in `index.css`:
- `.btn-burgundy` - Primary button
- `.btn-burgundy-outline` - Secondary button
- `.card-glass` - Glassmorphic cards
- `.gradient-burgundy` - Burgundy gradient background
- `.transition-smooth` - Smooth CSS transitions

## 📦 Dependencies

- **React 18** - UI framework
- **React Router v6** - Navigation
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **Lucide React** - Icons
- **Axios** - HTTP client
- **Vite** - Build tool
- **TypeScript** - Type safety

## 🔌 API Integration

The frontend connects to the backend at `http://localhost:8000`:

```
Endpoints:
- POST /auth/login
- POST /auth/signup
- POST /auth/oauth
- GET /api/v1/sessions
- POST /api/v1/sessions
- GET /api/v1/sessions/{id}
- DELETE /api/v1/sessions/{id}
- POST /api/v1/sessions/{id}/messages
```

## 🚢 Deployment

### Build for production
```bash
npm run build
```

### Deploy to platforms
- **Vercel**: Connect your repository, no config needed
- **Netlify**: Connect your repository, set build command to `npm run build`
- **AWS**: Build and deploy to S3 + CloudFront
- **Docker**: Create Dockerfile using Node base image

## 📱 Responsive Breakpoints

- Mobile: < 640px
- Tablet: 640px - 1024px
- Desktop: > 1024px

## ♿ Accessibility

- Semantic HTML
- ARIA labels where needed
- Keyboard navigation
- Color contrast compliant
- Focus states on interactive elements

## 🔒 Security

- Secure token storage in localStorage
- HTTPS enforced in production
- CORS configuration
- Input validation
- XSS protection via React

## 📊 Analytics & Tracking

Ready to integrate:
- Google Analytics
- Mixpanel
- Segment
- Custom event tracking

## 🎓 Learn More

- [Tailwind CSS Docs](https://tailwindcss.com)
- [React Documentation](https://react.dev)
- [Zustand Guide](https://github.com/pmndrs/zustand)
- [Vite Guide](https://vitejs.dev)

## 📝 License

MIT License - Use for personal or commercial projects

---

**Built with ❤️ for intelligent conversations**

