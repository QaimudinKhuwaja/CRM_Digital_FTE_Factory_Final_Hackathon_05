# TechCorp Support Frontend

A modern, responsive Next.js + Tailwind CSS frontend for the Customer Success FTE (Digital FTE Hackathon 5).

## Features

- 🏠 **Home Page** - Landing page with stats, features, and how-it-works sections
- 📝 **Support Form** - Multi-channel support request submission with validation
- 🔍 **Ticket Tracking** - Real-time ticket status and conversation history
- 📊 **Analytics Dashboard** - Charts and metrics for support performance
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile
- 🎨 **Modern UI** - Built with Tailwind CSS and custom animations
- ⚡ **Fast Performance** - Optimized with Next.js server-side rendering

## Tech Stack

- **Framework:** Next.js 14
- **Styling:** Tailwind CSS
- **Language:** TypeScript
- **Charts:** Recharts
- **HTTP Client:** Axios
- **Notifications:** React Hot Toast
- **Icons:** Lucide React

## Getting Started

### Prerequisites

- Node.js 18+ installed
- npm or yarn package manager

### Installation

1. **Navigate to the frontend directory:**
   ```bash
   cd C:\Users\Aaman\Desktop\Digital-FTE-Hackathon-5\frontend-nextjs
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment variables:**
   
   The `.env.local` file is already created with default values:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Start the development server:**
   ```bash
   npm run dev
   ```

5. **Open your browser:**
   
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
frontend-nextjs/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── analytics/          # Analytics dashboard page
│   │   ├── support/            # Support form page
│   │   ├── track/              # Ticket tracking page
│   │   ├── globals.css         # Global styles
│   │   ├── layout.tsx          # Root layout
│   │   └── page.tsx            # Home page
│   ├── components/             # React components
│   │   ├── Navbar.tsx          # Navigation bar
│   │   ├── Footer.tsx          # Footer
│   │   ├── HomeContent.tsx     # Home page content
│   │   ├── SupportForm.tsx     # Support form component
│   │   ├── TrackTicket.tsx     # Ticket tracking component
│   │   └── AnalyticsDashboard.tsx  # Analytics dashboard
│   └── lib/                    # Utilities
│       └── api.ts              # API client
├── .env.local                  # Environment variables
├── next.config.js              # Next.js configuration
├── tailwind.config.js          # Tailwind CSS configuration
├── tsconfig.json               # TypeScript configuration
└── package.json                # Dependencies
```

## Pages

### Home Page (`/`)
- Hero section with CTA buttons
- Live statistics (tickets handled, response time, satisfaction, uptime)
- Feature cards (Instant Responses, 24/7 Availability, Multi-Channel)
- How-it-works section (3 steps)
- Call-to-action section

### Support Page (`/support`)
- Support request form with validation
- Category and priority selection
- Channel preference (Email, WhatsApp, Web Form)
- Quick example templates
- Real-time character count
- Success confirmation with ticket ID

### Track Ticket Page (`/track`)
- Ticket ID search
- Ticket status display
- Conversation timeline with messages
- Sentiment indicators
- Demo tickets for testing

### Analytics Page (`/analytics`)
- Key metrics cards
- Tickets over time chart
- Category distribution pie chart
- Channel comparison bar chart
- Sentiment distribution
- Recent activity table

## API Integration

The frontend connects to the backend API at `http://localhost:8000` by default.

### API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/support/submit` | POST | Submit support ticket |
| `/support/ticket/{id}` | GET | Get ticket status |
| `/metrics/summary` | GET | Get metrics summary |
| `/metrics/channels` | GET | Get channel metrics |

### Demo Mode

If the API is not available, the frontend automatically falls back to demo data for testing purposes.

## Customization

### Colors

Edit `tailwind.config.js` to customize colors:

```js
theme: {
  extend: {
    colors: {
      primary: {
        // Customize primary color palette
      },
    },
  },
}
```

### API URL

Change the API URL in `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://your-api-url.com
```

## Scripts

| Script | Description |
|--------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm start` | Start production server |
| `npm run lint` | Run ESLint |

## Building for Production

1. **Build the application:**
   ```bash
   npm run build
   ```

2. **Start production server:**
   ```bash
   npm start
   ```

3. **Deploy:**
   
   The `build` folder contains the production-ready files. Deploy to your preferred hosting:
   - Vercel (recommended for Next.js)
   - Netlify
   - AWS
   - Docker

## Development Tips

1. **Hot Reload:** Changes to components automatically refresh in development
2. **TypeScript:** Use TypeScript for type safety and better IDE support
3. **Tailwind:** Use Tailwind utility classes for styling
4. **Components:** Keep components small and focused
5. **API Client:** All API calls go through `src/lib/api.ts`

## Troubleshooting

### Port Already in Use

If port 3000 is already in use:
```bash
npm run dev -- -p 3001
```

### API Not Connecting

1. Check if backend is running: `http://localhost:8000/health`
2. Update `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check CORS settings on backend

### Build Errors

Clear Next.js cache:
```bash
rm -rf .next
npm run build
```

## License

MIT License - Built for Hackathon 5

## Support

For issues or questions, create a ticket at `/support` or contact the development team.
