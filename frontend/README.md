# Siyame Frontend

React-based frontend for the Siyame GenAI startup validation platform.

## Features

- Modern responsive design with Tailwind CSS
- User authentication (login/register)
- Document upload with drag & drop
- Multi-step guided questionnaire
- Interactive report visualization
- Report history management
- Real-time API communication with backend

## Getting Started

### Prerequisites

- Node.js 16+ and npm
- Backend API running on http://localhost:8000

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at http://localhost:3000

### Environment Variables

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   ├── pages/              # Page components
│   ├── contexts/           # React contexts (Auth)
│   ├── config/             # API configuration
│   └── App.tsx             # Main app component
├── public/                 # Static assets
└── package.json           # Dependencies and scripts
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## API Integration

The frontend communicates with the backend API through:

- Authentication endpoints for login/register
- Document upload for business plan analysis
- Questionnaire submission for guided analysis
- Report retrieval and management

All API calls are centralized in `src/config/api.ts` for easy maintenance.