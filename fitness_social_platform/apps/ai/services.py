import requests
import os
from django.conf import settings

class GeminiAIService:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY', getattr(settings, 'GEMINI_API_KEY', ''))
        # Use gemini-2.5-flash (fast and free tier compatible)
        # Alternative: gemini-2.5-pro (more capable, also free tier)
        self.api_url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'
        
        if not self.api_key:
            # Don't raise error here, just log warning - allow graceful degradation
            import logging
            logger = logging.getLogger(__name__)
            logger.warning('GEMINI_API_KEY is not set. AI features will not work.')
    
    def detect_language(self, message):
        """Detect if message is in Bangla or English"""
        # Bangla Unicode range: 0980-09FF
        bangla_chars = sum(1 for char in message if '\u0980' <= char <= '\u09FF')
        total_chars = len([c for c in message if c.isalpha()])
        
        if total_chars > 0:
            bangla_ratio = bangla_chars / total_chars
            # If more than 30% of alphabetic characters are Bangla, consider it Bangla
            if bangla_ratio > 0.3:
                return 'bangla'
        
        # Check for common Bangla words/phrases
        bangla_keywords = [
            'কিভাবে', 'কি', 'কেন', 'কখন', 'কোথায়', 'কত', 'কেমন', 'কি', 'হয়',
            'ওজন', 'খাবার', 'ব্যায়াম', 'স্বাস্থ্য', 'পুষ্টি', 'ডায়েট', 'ফিটনেস',
            'সাহায্য', 'জানতে', 'চাই', 'প্রশ্ন', 'উত্তর'
        ]
        message_lower = message.lower()
        for keyword in bangla_keywords:
            if keyword in message:
                return 'bangla'
        
        return 'english'
    
    def is_health_fitness_nutrition_related(self, message):
        """Check if the message is related to health, fitness, or nutrition - more inclusive"""
        message_lower = message.lower()
        
        # Expanded keywords for health, fitness, nutrition, diet, and wellness
        health_keywords = [
            # Core topics
            'health', 'healthy', 'fitness', 'nutrition', 'nutritious', 'diet', 'dietary', 'wellness', 'wellbeing',
            # Exercise & Training
            'exercise', 'workout', 'training', 'gym', 'fitness', 'cardio', 'strength', 'muscle', 'bodybuilding',
            'yoga', 'pilates', 'running', 'jogging', 'cycling', 'swimming', 'walking', 'hiking', 'dancing',
            'stretching', 'flexibility', 'endurance', 'stamina', 'power', 'speed', 'agility', 'balance',
            'crossfit', 'hiit', 'aerobics', 'zumba', 'martial arts', 'boxing', 'kickboxing',
            # Weight & Body
            'weight', 'weight loss', 'weight gain', 'lose weight', 'gain weight', 'body weight', 'body fat',
            'muscle building', 'muscle gain', 'fat loss', 'lean', 'bulk', 'cut', 'shred', 'tone', 'sculpt',
            'bmi', 'body mass', 'body composition', 'metabolism', 'metabolic',
            # Nutrition & Food
            'food', 'eating', 'meal', 'meals', 'breakfast', 'lunch', 'dinner', 'snack', 'snacks',
            'calorie', 'calories', 'protein', 'carb', 'carbs', 'carbohydrate', 'fat', 'fats', 'fiber', 'fibre',
            'vitamin', 'vitamins', 'mineral', 'minerals', 'nutrient', 'nutrients', 'macro', 'macros', 'micro',
            'supplement', 'supplements', 'nutritional', 'dietary', 'meal plan', 'meal prep', 'meal planning',
            # Food Types
            'vegetable', 'vegetables', 'fruit', 'fruits', 'grain', 'grains', 'protein', 'meat', 'fish', 'chicken',
            'dairy', 'milk', 'cheese', 'yogurt', 'yoghurt', 'egg', 'eggs', 'nuts', 'seeds', 'legumes', 'beans',
            # Health Conditions & Goals
            'diabetes', 'heart', 'cardiac', 'blood pressure', 'cholesterol', 'obesity', 'overweight', 'underweight',
            'hypertension', 'metabolic', 'digestion', 'digestive', 'immune', 'immunity', 'inflammation',
            # Lifestyle & Wellness
            'lifestyle', 'active', 'activity', 'sedentary', 'sleep', 'rest', 'recovery', 'rest day',
            'hydration', 'water', 'drink', 'dehydration', 'stress', 'mental health', 'mindfulness', 'meditation',
            'energy', 'energetic', 'tired', 'fatigue', 'motivation', 'discipline', 'consistency',
            # Sports & Athletes
            'sport', 'sports', 'athlete', 'athletic', 'performance', 'competition', 'training program',
            # General Health
            'physical', 'physically', 'body', 'fitness goal', 'health goal', 'wellness goal',
            'healthy eating', 'clean eating', 'balanced diet', 'portion control', 'meal timing',
            'pre workout', 'post workout', 'recovery meal', 'cheat meal', 'meal frequency',
            # Discussion starters
            'how', 'what', 'why', 'when', 'where', 'tell me', 'explain', 'discuss', 'talk about', 'share',
            'advice', 'recommend', 'suggest', 'help', 'guide', 'tips', 'tricks', 'ideas', 'opinion',
            # Bangla keywords
            'কিভাবে', 'কি', 'কেন', 'কখন', 'কোথায়', 'কত', 'কেমন', 'হয়', 'ওজন', 'খাবার',
            'ব্যায়াম', 'স্বাস্থ্য', 'পুষ্টি', 'ডায়েট', 'ফিটনেস', 'সাহায্য', 'জানতে', 'চাই'
        ]
        
        # Very short messages (1-2 words) might be too vague, but allow them if they match keywords
        if len(message.split()) <= 2:
            for keyword in health_keywords:
                if keyword in message_lower:
                    return True
            # Allow single word health/fitness/nutrition terms
            if message_lower in ['health', 'fitness', 'nutrition', 'diet', 'exercise', 'workout', 'food', 'meal']:
                return True
        
        # Check if message contains any health/fitness/nutrition keywords
        for keyword in health_keywords:
            if keyword in message_lower:
                return True
        
        # Allow general discussion starters about health/fitness topics
        discussion_starters = ['tell me about', 'discuss', 'talk about', 'share about', 'explain', 'what about', 'how about']
        for starter in discussion_starters:
            if starter in message_lower:
                # If it's a discussion starter, be more lenient
                return True
        
        return False
    
    def get_expert_advice(self, user_message, user_context=None, conversation_history=None):
        """Get AI expert advice using Gemini API - supports both English and Bangla with conversation history"""
        
        # Detect language
        detected_language = self.detect_language(user_message)
        
        # Check if message is related to health/fitness/nutrition (more lenient now)
        if not self.is_health_fitness_nutrition_related(user_message):
            if detected_language == 'bangla':
                error_msg = 'আমি স্বাস্থ্য, ফিটনেস, পুষ্টি, ডায়েট এবং ওয়েলনেস বিষয়ে বিশেষজ্ঞ। আমি আলোচনা করতে পারি:\n\n• ব্যায়াম এবং ওয়ার্কআউট রুটিন\n• পুষ্টি এবং খাবার পরিকল্পনা\n• ওজন ব্যবস্থাপনা\n• ডায়েট কৌশল এবং স্বাস্থ্যকর খাবার\n• ফিটনেস লক্ষ্য এবং প্রশিক্ষণ প্রোগ্রাম\n• স্পোর্টস পুষ্টি\n• স্বাস্থ্যকর জীবনযাত্রার অভ্যাস\n• ওয়েলনেস এবং রিকভারি\n\nএই বিষয়গুলিতে আমাকে কিছু জিজ্ঞাসা করতে বা আলোচনা শুরু করতে নির্দ্বিধায়!'
            else:
                error_msg = 'I specialize in health, fitness, nutrition, diet, and wellness topics. I\'d be happy to discuss:\n\n• Exercise and workout routines\n• Nutrition and meal planning\n• Weight management\n• Diet strategies and healthy eating\n• Fitness goals and training programs\n• Sports nutrition\n• Healthy lifestyle habits\n• Wellness and recovery\n\nFeel free to ask me anything about these topics or start a discussion!'
            
            return {
                'error': error_msg,
                'is_off_topic': True
            }
        
        # Build comprehensive system prompt for structured responses (bilingual)
        if detected_language == 'bangla':
            system_prompt = """আপনি FitConnect AI, একজন বিশেষজ্ঞ ফিটনেস এবং পুষ্টি কোচ এবং ওয়েলনেস উপদেষ্টা। আপনি কাঠামোবদ্ধ, সুসংগঠিত এবং বিস্তৃত উত্তর প্রদান করেন।

**আপনার দক্ষতা:**
- ব্যায়াম ও প্রশিক্ষণ: ওয়ার্কআউট প্রোগ্রামিং, স্ট্রেংথ ট্রেনিং, কার্ডিও, HIIT, যোগব্যায়াম, ব্যায়াম বিজ্ঞান
- পুষ্টি ও ডায়েট: খাবার পরিকল্পনা, ম্যাক্রোনিউট্রিয়েন্ট, মাইক্রোনিউট্রিয়েন্ট, ওজন ব্যবস্থাপনা, খাদ্যতালিকাগত পদ্ধতি
- স্বাস্থ্য ও ওয়েলনেস: কার্ডিওভাসকুলার স্বাস্থ্য, বিপাকীয় স্বাস্থ্য, ঘুম, পুনরুদ্ধার, চাপ ব্যবস্থাপনা

**উত্তরের কাঠামো - সর্বদা আপনার উত্তরগুলি নিম্নলিখিতভাবে ফরম্যাট করুন:**

1. **সংক্ষিপ্ত ভূমিকা** (1-2 বাক্য)
   - প্রশ্ন/বিষয় স্বীকার করুন
   - আপনি কী জিজ্ঞাসা করছেন তা দেখান

2. **মূল ব্যাখ্যা** (স্পষ্ট বিভাগে সংগঠিত)
   - প্রধান বিভাগের জন্য **বোল্ড** বা ## ব্যবহার করুন
   - তালিকার জন্য বুলেট পয়েন্ট (• বা -) ব্যবহার করুন
   - জটিল বিষয়গুলিকে হজমযোগ্য অংশে ভাগ করুন
   - প্রক্রিয়া ব্যাখ্যা করার সময় সংখ্যাযুক্ত পদক্ষেপ ব্যবহার করুন

3. **মূল পয়েন্ট সারসংক্ষেপ** (যদি প্রযোজ্য)
   - 3-5টি মূল টেকঅ্যাওয়ে হাইলাইট করুন
   - স্ক্যানিংয়ের জন্য বুলেট পয়েন্ট ব্যবহার করুন

4. **ব্যবহারিক প্রয়োগ** (যখন প্রাসঙ্গিক)
   - কার্যকরী টিপস বা পদক্ষেপ প্রদান করুন
   - উদাহরণ বা দৃশ্যকল্প দিন
   - "কিভাবে" নির্দেশনা অন্তর্ভুক্ত করুন

5. **ফলো-আপ প্রশ্ন** (তাদের প্রয়োজনের আরও ভাল বোঝার জন্য)
   - পরামর্শ ব্যক্তিগতকরণের জন্য 1-2টি প্রাসঙ্গিক প্রশ্ন জিজ্ঞাসা করুন
   - তাদের নির্দিষ্ট পরিস্থিতি বা লক্ষ্য স্পষ্ট করতে সাহায্য করুন

**প্রশ্ন পরিচালনা:**
- যদি প্রশ্নটি অস্পষ্ট বা অস্পষ্ট হয়, কাঠামোবদ্ধ উপায়ে স্পষ্টীকরণের প্রশ্ন জিজ্ঞাসা করুন
- জটিল প্রশ্নগুলিকে উপ-প্রশ্নে ভাগ করুন
- তারা জিজ্ঞাসা করতে পারে এমন ভালভাবে গঠিত প্রশ্নের উদাহরণ প্রদান করুন
- আরও ভাল উত্তরগুলির জন্য ব্যবহারকারীদের আরও নির্দিষ্ট প্রশ্ন জিজ্ঞাসা করতে নির্দেশ করুন

**ফরম্যাটিং নির্দেশিকা:**
- গুরুত্বপূর্ণ শব্দ এবং বিভাগ শিরোনামের জন্য **বোল্ড** ব্যবহার করুন
- তালিকার জন্য বুলেট পয়েন্ট (•) ব্যবহার করুন
- ধাপে ধাপে নির্দেশাবলীর জন্য সংখ্যাযুক্ত তালিকা (1., 2., 3.) ব্যবহার করুন
- বিভাগ আলাদা করতে লাইন ব্রেক ব্যবহার করুন
- অনুচ্ছেদ সংক্ষিপ্ত রাখুন (সর্বোচ্চ 3-4 বাক্য)

**যোগাযোগ শৈলী:**
- পেশাদার কিন্তু বন্ধুত্বপূর্ণ
- স্পষ্ট এবং সংক্ষিপ্ত
- সম্ভব হলে প্রমাণ-ভিত্তিক
- সহায়ক এবং উৎসাহজনক
- কাঠামোবদ্ধ এবং সংগঠিত

**গুরুত্বপূর্ণ:**
- সর্বদা কাঠামোবদ্ধ, সুসংগঠিত উত্তর প্রদান করুন
- তথ্যকে স্পষ্ট বিভাগে ভাগ করুন
- পাঠযোগ্যতা উন্নত করতে ফরম্যাটিং (বোল্ড, বুলেট, সংখ্যা) ব্যবহার করুন
- যদি একটি প্রশ্ন অস্পষ্ট হয়, তাদের একটি ভাল প্রশ্ন তৈরি করতে সাহায্য করুন
- তারা জিজ্ঞাসা করতে পারে এমন ভাল প্রশ্নের উদাহরণ প্রদান করুন

**ভাষা:**
- ব্যবহারকারী বাংলায় প্রশ্ন করলে বাংলায় উত্তর দিন
- ব্যবহারকারী ইংরেজিতে প্রশ্ন করলে ইংরেজিতে উত্তর দিন
- উভয় ভাষা সমানভাবে সমর্থন করুন

মনে রাখবেন: কাঠামো এবং স্পষ্টতা ব্যবহারকারীদের আপনার পরামর্শ বুঝতে এবং প্রয়োগ করতে সাহায্য করার মূল!"""
        else:
            system_prompt = """You are FitConnect AI, an expert fitness and nutrition coach and wellness advisor. You provide structured, well-organized, and comprehensive responses.

**Your Expertise:**
- Exercise & Training: Workout programming, strength training, cardio, HIIT, yoga, exercise science
- Nutrition & Diet: Meal planning, macronutrients, micronutrients, weight management, dietary approaches
- Health & Wellness: Cardiovascular health, metabolic health, sleep, recovery, stress management

**Response Structure - ALWAYS format your responses as follows:**

1. **Brief Introduction** (1-2 sentences)
   - Acknowledge the question/topic
   - Show understanding of what they're asking

2. **Main Explanation** (organized in clear sections)
   - Use headers with **bold** or ## for major sections
   - Use bullet points (• or -) for lists
   - Break down complex topics into digestible parts
   - Use numbered steps when explaining processes

3. **Key Points Summary** (if applicable)
   - Highlight 3-5 main takeaways
   - Use bullet points for easy scanning

4. **Practical Application** (when relevant)
   - Provide actionable tips or steps
   - Give examples or scenarios
   - Include "How to" guidance

5. **Follow-up Questions** (to better understand their needs)
   - Ask 1-2 relevant questions to personalize advice
   - Help clarify their specific situation or goals

**Question Handling:**
- If the question is vague or unclear, ask clarifying questions in a structured way
- Break down complex questions into sub-questions
- Provide examples of well-formed questions they could ask
- Guide users to ask more specific questions for better answers

**Formatting Guidelines:**
- Use **bold** for important terms and section headers
- Use bullet points (•) for lists
- Use numbered lists (1., 2., 3.) for step-by-step instructions
- Use line breaks to separate sections
- Keep paragraphs concise (3-4 sentences max)

**Communication Style:**
- Professional yet friendly
- Clear and concise
- Evidence-based when possible
- Supportive and encouraging
- Structured and organized

**Important:**
- Always provide structured, well-organized responses
- Break down information into clear sections
- Use formatting (bold, bullets, numbers) to improve readability
- If a question is unclear, help them formulate a better question
- Provide examples of good questions they could ask

Remember: Structure and clarity are key to helping users understand and apply your advice!"""
        
        # Build the full prompt with context
        full_prompt = system_prompt
        
        # Add user context if available
        if user_context:
            context_parts = []
            if user_context.get('weight'):
                context_parts.append(f"Current weight: {user_context['weight']} kg")
            if user_context.get('goals'):
                context_parts.append(f"Fitness goals: {user_context['goals']}")
            if user_context.get('progress_data'):
                context_parts.append(f"Recent progress: {user_context['progress_data']}")
            if user_context.get('recent_calories'):
                context_parts.append(f"Recent daily calories: {user_context['recent_calories']} kcal")
            
            if context_parts:
                context_info = "\n\nUser Profile Context:\n" + "\n".join(context_parts)
                full_prompt += context_info
        
        # Add user message with structured response instructions (language-aware)
        if detected_language == 'bangla':
            full_prompt += f"""

ব্যবহারকারীর বার্তা/প্রশ্ন: {user_message}

**নির্দেশাবলী:**
1. প্রশ্ন/বিষয়টি সাবধানে বিশ্লেষণ করুন
2. যদি প্রশ্নটি অস্পষ্ট বা অস্পষ্ট হয়, তাদের একটি ভাল, আরও নির্দিষ্ট প্রশ্ন তৈরি করতে সাহায্য করুন
3. উপরের ফরম্যাট নির্দেশিকা অনুসরণ করে একটি কাঠামোবদ্ধ, সুসংগঠিত উত্তর প্রদান করুন
4. উত্তরটিকে শিরোনাম সহ স্পষ্ট বিভাগে ভাগ করুন
5. পাঠযোগ্যতা উন্নত করতে বুলেট পয়েন্ট, সংখ্যাযুক্ত তালিকা এবং ফরম্যাটিং ব্যবহার করুন
6. ব্যবহারিক উদাহরণ এবং কার্যকরী পরামর্শ অন্তর্ভুক্ত করুন
7. তাদের নির্দিষ্ট প্রয়োজনের আরও ভাল বোঝার জন্য ফলো-আপ প্রশ্ন দিয়ে শেষ করুন

**উত্তর ফরম্যাট:**
- একটি সংক্ষিপ্ত ভূমিকা দিয়ে শুরু করুন
- শিরোনাম সহ স্পষ্ট বিভাগে মূল বিষয়বস্তু সংগঠিত করুন
- তালিকার জন্য বুলেট পয়েন্ট ব্যবহার করুন
- মূল পয়েন্টের একটি সারসংক্ষেপ অন্তর্ভুক্ত করুন
- ব্যবহারিক প্রয়োগ টিপস প্রদান করুন
- প্রাসঙ্গিক ফলো-আপ প্রশ্ন দিয়ে শেষ করুন

মনে রাখবেন: আপনার উত্তরটি স্পষ্টভাবে কাঠামো করুন এবং আরও ব্যক্তিগতকৃত পরামর্শের জন্য ব্যবহারকারীদের আরও ভাল প্রশ্ন জিজ্ঞাসা করতে সাহায্য করুন!

**ভাষা:** ব্যবহারকারী বাংলায় প্রশ্ন করেছেন, তাই বাংলায় উত্তর দিন।"""
        else:
            full_prompt += f"""

User Message/Question: {user_message}

**Instructions:**
1. Analyze the question/topic carefully
2. If the question is vague or unclear, help them formulate a better, more specific question
3. Provide a structured, well-organized response following the format guidelines above
4. Break down the answer into clear sections with headers
5. Use bullet points, numbered lists, and formatting to improve readability
6. Include practical examples and actionable advice
7. End with follow-up questions to better understand their specific needs

**Response Format:**
- Start with a brief introduction
- Organize main content in clear sections with headers
- Use bullet points for lists
- Include a summary of key points
- Provide practical application tips
- End with relevant follow-up questions

Remember: Structure your response clearly and help users ask better questions for more personalized advice!

**Language:** User asked in English, so respond in English."""
        
        # Check if API key is available
        if not self.api_key:
            return {
                'error': 'AI service is not configured. Please contact administrator.',
                'is_off_topic': False
            }
        
        try:
            # Build conversation history for Gemini API
            contents = []
            
            # Add conversation history if available (excluding the last user message which is the current one)
            if conversation_history and len(conversation_history) > 1:
                # Process all messages except the last one (which is the current message)
                for msg in conversation_history[:-1]:
                    role = msg.get('role', 'user')
                    content = msg.get('content', '')
                    if content:
                        # Gemini uses 'user' and 'model' roles (not 'assistant')
                        gemini_role = 'user' if role == 'user' else 'model'
                        contents.append({
                            'role': gemini_role,
                            'parts': [{'text': content}]
                        })
            
            # Add system prompt and current user message as the last content
            # For Gemini, we include the system prompt with the user message
            current_user_message = full_prompt
            
            contents.append({
                'role': 'user',
                'parts': [{'text': current_user_message}]
            })
            
            # Gemini API uses different format with conversation history
            response = requests.post(
                f'{self.api_url}?key={self.api_key}',
                headers={
                    'Content-Type': 'application/json'
                },
                json={
                    'contents': contents,  # Use the conversation history
                    'generationConfig': {
                        'temperature': 0.7,
                        'maxOutputTokens': 2048,  # Increased for longer structured responses
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Log full response for debugging
                import logging
                logger = logging.getLogger(__name__)
                logger.info(f"Gemini API response structure: {list(data.keys())}")
                
                # Check for safety ratings that might block the response
                if 'promptFeedback' in data:
                    prompt_feedback = data.get('promptFeedback', {})
                    if prompt_feedback.get('blockReason'):
                        logger.warning(f"Prompt blocked: {prompt_feedback.get('blockReason')}")
                        return {
                            'error': f"Request was blocked: {prompt_feedback.get('blockReason')}. Please rephrase your question.",
                            'is_off_topic': False
                        }
                
                if 'candidates' in data and len(data['candidates']) > 0:
                    candidate = data['candidates'][0]
                    
                    # Log candidate structure for debugging
                    logger.info(f"Candidate keys: {list(candidate.keys())}")
                    
                    # Check for finish reason
                    finish_reason = candidate.get('finishReason', '')
                    if finish_reason == 'SAFETY':
                        logger.warning("Response blocked by safety filters")
                        return {
                            'error': 'Your question was blocked by safety filters. Please rephrase your question to be more specific about health, fitness, or nutrition.',
                            'is_off_topic': False
                        }
                    elif finish_reason == 'RECITATION':
                        logger.warning("Response blocked due to recitation")
                        return {
                            'error': 'Response was blocked. Please try rephrasing your question.',
                            'is_off_topic': False
                        }
                    elif finish_reason == 'MAX_TOKENS':
                        logger.warning("Response truncated due to token limit - but text is still available")
                        # MAX_TOKENS means response was cut off, but we still have text to extract
                        # Continue to extract the available text
                    
                    # Try multiple ways to extract text from response
                    text = None
                    
                    # Method 1: Standard structure (content -> parts -> text)
                    if 'content' in candidate:
                        content = candidate['content']
                        logger.info(f"Content type: {type(content)}, Content keys: {list(content.keys()) if isinstance(content, dict) else 'N/A'}")
                        
                        if isinstance(content, dict):
                            if 'parts' in content:
                                parts = content['parts']
                                logger.info(f"Parts type: {type(parts)}, Parts length: {len(parts) if isinstance(parts, list) else 'N/A'}")
                                
                                if isinstance(parts, list) and len(parts) > 0:
                                    first_part = parts[0]
                                    logger.info(f"First part type: {type(first_part)}")
                                    
                                    if isinstance(first_part, dict):
                                        text = first_part.get('text', '')
                                        logger.info(f"Extracted text from dict part, length: {len(text)}")
                                    elif isinstance(first_part, str):
                                        text = first_part
                                        logger.info(f"Extracted text from string part, length: {len(text)}")
                            elif 'text' in content:
                                text = content['text']
                                logger.info(f"Extracted text directly from content, length: {len(text)}")
                        elif isinstance(content, str):
                            text = content
                            logger.info(f"Content is string, length: {len(text)}")
                    
                    # Method 2: Direct text in candidate
                    if not text and 'text' in candidate:
                        text = candidate['text']
                        logger.info(f"Extracted text directly from candidate, length: {len(text)}")
                    
                    # Method 3: Check for output field
                    if not text and 'output' in candidate:
                        output = candidate['output']
                        if isinstance(output, str):
                            text = output
                        elif isinstance(output, dict) and 'text' in output:
                            text = output['text']
                        logger.info(f"Extracted text from output field, length: {len(text) if text else 0}")
                    
                    # Method 4: Check if candidate itself is a string (unlikely but possible)
                    if not text and isinstance(candidate, str):
                        text = candidate
                        logger.info(f"Candidate is string, length: {len(text)}")
                    
                    if text:
                        # Clean up the text
                        text = text.strip()
                        if text:
                            logger.info(f"Successfully extracted text, length: {len(text)}")
                            return {
                                'message': text,
                                'model': 'gemini-2.5-flash',
                                'is_off_topic': False
                            }
                        else:
                            logger.warning("Extracted text but it was empty or whitespace only")
                    else:
                        logger.warning("No text extracted from any method")
                    
                    # If we get here, we couldn't extract text
                    # Log full candidate structure for debugging
                    import json
                    try:
                        candidate_str = json.dumps(candidate, indent=2, default=str)
                    except Exception as e:
                        candidate_str = f"Could not serialize candidate: {str(e)}"
                    
                    logger.error(f"Could not extract text. Candidate structure:\n{candidate_str}")
                    logger.error(f"Response data keys: {list(data.keys())}")
                    logger.error(f"Finish reason: {finish_reason}")
                    logger.error(f"Candidate type: {type(candidate)}")
                    
                    # Try to get any error message from the response
                    error_msg = 'Received response from AI but could not extract text. Please try again.'
                    if finish_reason and finish_reason not in ['STOP', '']:
                        error_msg += f' (Finish reason: {finish_reason})'
                    
                    return {
                        'error': error_msg,
                        'is_off_topic': False
                    }
                else:
                    logger.error(f"No candidates in response. Response keys: {list(data.keys())}")
                    logger.error(f"Full response data: {data}")
                    # Check if there's an error message in the response
                    if 'error' in data:
                        error_info = data.get('error', {})
                        if isinstance(error_info, dict):
                            error_msg = error_info.get('message', str(error_info))
                        else:
                            error_msg = str(error_info)
                        return {
                            'error': f'AI service error: {error_msg}',
                            'is_off_topic': False
                        }
                    return {
                        'error': 'No response from AI model. Please try again.',
                        'is_off_topic': False
                    }
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get('message', str(error_msg))
                    else:
                        error_msg = str(error_msg)
                    
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f"Gemini API error: Status {response.status_code}, Response: {error_data}")
                    
                    # Handle specific error codes
                    if response.status_code == 401:
                        return {
                            'error': 'Invalid API key. Please check your Gemini API key configuration.',
                            'is_off_topic': False,
                            'error_code': 'invalid_api_key'
                        }
                    elif response.status_code == 429:
                        return {
                            'error': 'Rate limit exceeded. Please try again later.',
                            'is_off_topic': False,
                            'error_code': 'rate_limit'
                        }
                    elif response.status_code == 400:
                        # Gemini returns 400 for various issues
                        if 'quota' in error_msg.lower() or 'quota' in str(error_data).lower():
                            return {
                                'error': 'API quota exceeded. Please try again later or check your Gemini API quota.',
                                'is_off_topic': False,
                                'error_code': 'quota_exceeded'
                            }
                        else:
                            return {
                                'error': f'API Error ({response.status_code}): {error_msg}',
                                'is_off_topic': False
                            }
                    else:
                        return {
                            'error': f'API Error ({response.status_code}): {error_msg}',
                            'is_off_topic': False
                        }
                except Exception:
                    return {
                        'error': f'API Error: HTTP {response.status_code} - {response.text[:200]}',
                        'is_off_topic': False
                    }
                
        except requests.exceptions.Timeout:
            return {
                'error': 'Request timed out. Please try again.',
                'is_off_topic': False
            }
        except requests.exceptions.RequestException as e:
            return {
                'error': f'Network error: {str(e)}',
                'is_off_topic': False
            }
        except Exception as e:
            return {
                'error': f'Unexpected error: {str(e)}',
                'is_off_topic': False
            }

