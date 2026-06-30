# AI Expert Guidance - Google Gemini Integration (Free!)

## Setup Instructions

### 1. Get Free Gemini API Key

1. **Visit Google AI Studio:**
   - Go to: https://aistudio.google.com/
   - Sign in with your Google account (Gmail account works)

2. **Get API Key:**
   - Click on "Get API Key" button
   - Create a new API key (or use existing)
   - Copy the API key
   - **No credit card required for free tier!**

3. **Free Tier Limits:**
   - 60 requests per minute
   - 1,500 requests per day
   - Completely free!

### 2. Configure Environment Variable

Add the following to your `.env` file or environment variables:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Or add it to `settings.py`:

```python
GEMINI_API_KEY = config('GEMINI_API_KEY', default='your_key_here')
```

### 3. Install Required Package

The `requests` library should already be installed. If not:

```bash
pip install requests
```

### 4. Features

- **Health/Fitness/Nutrition Filtering**: Only answers questions related to health, fitness, and nutrition
- **Context-Aware Responses**: Uses user profile data (weight, goals, progress) for personalized advice
- **Real-time Chat**: Interactive chat interface with message history
- **Error Handling**: Graceful error handling with user-friendly messages

### 5. API Endpoint

- **URL**: `/api/v1/ai/chat/`
- **Method**: POST
- **Authentication**: Required (JWT Token)
- **Request Body**:
  ```json
  {
    "message": "How can I lose weight?"
  }
  ```
- **Response**:
  ```json
  {
    "message": "AI response text...",
    "model": "gemini-2.5-flash",
    "is_off_topic": false
  }
  ```

### 6. Usage

The AI Expert Guidance feature is available in the Experts page under the "AI Expert Guidance" tab.

Users can ask questions about:
- Fitness and exercise
- Nutrition and diet
- Weight management
- Health and wellness
- Workout plans
- Meal planning

The AI will politely decline questions not related to health, fitness, or nutrition.

## 🎉 Benefits of Google Gemini

- ✅ **Completely Free** - No credits or payments needed
- ✅ **Generous Limits** - 60 requests/minute, 1,500/day
- ✅ **High Quality** - Google's advanced AI model
- ✅ **Reliable** - Google's infrastructure
- ✅ **Easy Setup** - Simple API key configuration

