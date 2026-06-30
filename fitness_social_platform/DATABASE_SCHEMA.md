# FitConnect - Complete Database Schema Documentation

## Overview
This document provides a comprehensive database schema for the FitConnect Fitness Social Platform. The platform is built using Django and includes multiple interconnected modules for user management, social features, fitness tracking, nutrition, community, gamification, experts, and notifications.

---

## Table of Contents
1. [Users Module](#users-module)
2. [Social Module](#social-module)
3. [Fitness Module](#fitness-module)
4. [Nutrition Module](#nutrition-module)
5. [Community Module](#community-module)
6. [Gamification Module](#gamification-module)
7. [Experts Module](#experts-module)
8. [Notifications Module](#notifications-module)
9. [Entity Relationship Diagram](#entity-relationship-diagram)
10. [Indexes and Constraints](#indexes-and-constraints)

---

## Users Module

### Table: `auth_user`
**Description:** Custom user model extending Django's AbstractUser. Uses email as the primary identifier.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | User ID |
| password | Varchar(128) | NOT NULL | Hashed password |
| last_login | DateTime | NULL | Last login timestamp |
| is_superuser | Boolean | NOT NULL, DEFAULT FALSE | Superuser flag |
| username | Varchar(150) | UNIQUE, NOT NULL | Username |
| first_name | Varchar(150) | NOT NULL | First name |
| last_name | Varchar(150) | NOT NULL | Last name |
| email | Varchar(254) | UNIQUE, NOT NULL | Email address (USERNAME_FIELD) |
| is_staff | Boolean | NOT NULL, DEFAULT FALSE | Staff flag |
| is_active | Boolean | NOT NULL, DEFAULT TRUE | Active status |
| date_joined | DateTime | NOT NULL, AUTO | Account creation date |
| is_verified | Boolean | NOT NULL, DEFAULT FALSE | Email verification status |

**Relationships:**
- One-to-One with `users_userprofile`
- One-to-Many with `social_post` (as author)
- One-to-Many with `social_follow` (as follower and following)
- One-to-Many with `social_like`
- One-to-Many with `social_comment`
- One-to-Many with `fitness_workoutplan`
- One-to-Many with `fitness_activitylog`
- One-to-Many with `fitness_progresstracker`
- One-to-Many with `fitness_connectedapp`
- One-to-Many with `nutrition_foodlog`
- One-to-One with `nutrition_usernutritiongoal`
- One-to-Many with `nutrition_recipe` (as author)
- One-to-Many with `community_communitygroup` (as creator)
- One-to-Many with `community_groupmember`
- One-to-Many with `community_challenge` (as creator)
- One-to-Many with `community_challengeparticipant`
- One-to-Many with `gamification_userbadge`
- One-to-Many with `gamification_activitystreak`
- One-to-One with `gamification_userpoints`
- One-to-Many with `experts_expertprofile`
- One-to-Many with `experts_article` (as author)
- One-to-Many with `experts_booking` (as user and expert)
- One-to-Many with `notifications_notification`

---

### Table: `users_userprofile`
**Description:** Extended user profile with fitness and personal information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Profile ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, UNIQUE, NOT NULL | User reference |
| bio | Text | MAX 500 chars | User biography |
| profile_picture | ImageField | NULL | Profile picture path |
| cover_photo | ImageField | NULL | Cover photo path |
| date_of_birth | Date | NULL | Date of birth |
| gender | Varchar(10) | NULL | Choices: male, female, other |
| location | Varchar(100) | NULL | User location |
| height_cm | Decimal(5,2) | NULL | Height in centimeters |
| initial_weight_kg | Decimal(5,2) | NULL | Initial weight in kg |
| current_weight_kg | Decimal(5,2) | NULL | Current weight in kg |
| target_weight_kg | Decimal(5,2) | NULL | Target weight in kg |
| fitness_goal | Varchar(20) | NULL | Choices: lose_weight, gain_muscle, maintenance, improve_endurance |
| activity_level | Varchar(20) | NOT NULL, DEFAULT 'sedentary' | Choices: sedentary, lightly_active, moderately_active, very_active |
| dietary_preference | Varchar(50) | NULL | Dietary preferences |
| privacy_setting | Varchar(15) | NOT NULL, DEFAULT 'public' | Choices: public, friends_only, private |
| email_notifications | Boolean | NOT NULL, DEFAULT TRUE | Email notifications enabled |
| push_notifications | Boolean | NOT NULL, DEFAULT TRUE | Push notifications enabled |
| reset_token | Varchar(100) | NULL | Password reset token |
| reset_token_expires | DateTime | NULL | Reset token expiration |
| email_verification_token | Varchar(100) | NULL | Email verification token |
| email_verification_token_expires | DateTime | NULL | Verification token expiration |
| is_completed | Boolean | NOT NULL, DEFAULT FALSE | Profile completion status |
| is_verified | Boolean | NOT NULL, DEFAULT FALSE | Email verification status |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Computed Properties:**
- `bmi`: Calculated from height and current_weight
- `bmr`: Basal Metabolic Rate (calculated from weight, height, age, gender)
- `calculate_streak()`: Activity streak calculation method

**Relationships:**
- One-to-One with `auth_user`

---

## Social Module

### Table: `social_follow`
**Description:** User follow relationships (follower-following).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Follow ID |
| follower_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Follower user ID |
| following_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Following user ID |
| created_at | DateTime | NOT NULL, AUTO | Follow timestamp |

**Constraints:**
- UNIQUE(follower_id, following_id)
- CHECK: follower_id ≠ following_id (no self-follow)

**Relationships:**
- Many-to-One with `auth_user` (as follower)
- Many-to-One with `auth_user` (as following)

---

### Table: `social_post`
**Description:** Social media posts with optional fitness data integration.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Post ID |
| author_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Post author |
| content_text | Text | NULL | Post text content |
| image | ImageField | NULL | Post image |
| post_type | Varchar(20) | NOT NULL, DEFAULT 'text' | Choices: text, workout, meal, progress, achievement |
| workout_log_id | Integer | FOREIGN KEY → fitness_activitylog.id, NULL | Related workout log |
| fitness_data | JSONField | NULL | JSON fitness data (workout/meal/activity) |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as author)
- Many-to-One with `fitness_activitylog` (optional)
- One-to-Many with `social_like`
- One-to-Many with `social_comment`

**Indexes:**
- Index on `created_at` (DESC ordering)

---

### Table: `social_like`
**Description:** Post likes by users.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Like ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User who liked |
| post_id | Integer | FOREIGN KEY → social_post.id, NOT NULL | Liked post |
| created_at | DateTime | NOT NULL, AUTO | Like timestamp |

**Constraints:**
- UNIQUE(user_id, post_id)

**Relationships:**
- Many-to-One with `auth_user`
- Many-to-One with `social_post`

---

### Table: `social_comment`
**Description:** Comments on posts.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Comment ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Comment author |
| post_id | Integer | FOREIGN KEY → social_post.id, NOT NULL | Commented post |
| content | Varchar(500) | NOT NULL | Comment text |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- Many-to-One with `auth_user`
- Many-to-One with `social_post`

**Indexes:**
- Index on `created_at` (ASC ordering)

---

## Fitness Module

### Table: `fitness_workout`
**Description:** Workout templates/exercises.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Workout ID |
| name | Varchar(200) | NOT NULL | Workout name (English) |
| name_bn | Varchar(200) | NOT NULL | Workout name (Bengali) |
| description | Text | NULL | Workout description |
| instructions | Text | NULL | Workout instructions |
| video_url | URLField | NULL | Video URL |
| image | ImageField | NULL | Workout image |
| difficulty_level | Varchar(15) | NOT NULL, DEFAULT 'beginner' | Choices: beginner, intermediate, advanced |
| target_muscle_group | Varchar(100) | NULL | Target muscle groups |
| equipment_needed | Varchar(200) | NULL | Required equipment |
| duration_minutes | Integer | NULL | Duration in minutes |
| calories_per_hour | Integer | NULL | Calories burned per hour |
| category | Varchar(15) | NOT NULL, DEFAULT 'cardio' | Choices: cardio, strength, flexibility, sports |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- One-to-Many with `fitness_workoutplan`

---

### Table: `fitness_workoutplan`
**Description:** User workout plans/schedules.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Plan ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Plan owner |
| workout_id | Integer | FOREIGN KEY → fitness_workout.id, NOT NULL | Workout reference |
| day_of_week | Varchar(10) | NOT NULL | Choices: monday, tuesday, wednesday, thursday, friday, saturday, sunday |
| reminder_time | Time | NULL | Reminder time |
| sets | Integer | NOT NULL, DEFAULT 3 | Number of sets |
| reps | Integer | NOT NULL, DEFAULT 10 | Number of repetitions |
| weight_kg | Decimal(5,2) | NULL | Weight in kg |
| notes | Text | NULL | Additional notes |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Constraints:**
- UNIQUE(user_id, workout_id, day_of_week)

**Relationships:**
- Many-to-One with `auth_user`
- Many-to-One with `fitness_workout`

---

### Table: `fitness_activitylog`
**Description:** Logged fitness activities.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Activity log ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User who performed activity |
| activity_type | Varchar(20) | NOT NULL | Choices: running, cycling, swimming, walking, workout, yoga, strength |
| date_time | DateTime | NOT NULL | Activity date and time |
| duration_minutes | Integer | NOT NULL | Duration in minutes |
| distance_km | Decimal(6,2) | NULL | Distance in kilometers |
| calories_burned | Integer | NULL | Calories burned |
| steps_count | Integer | NULL | Steps taken |
| heart_rate_avg | Integer | NULL | Average heart rate |
| source | Varchar(15) | NOT NULL, DEFAULT 'manual' | Choices: manual, strava, fitbit, google_fit, apple_health, garmin |
| external_activity_id | Varchar(100) | NULL | External app activity ID |
| raw_data | JSONField | NULL | Raw activity data |
| notes | Text | NULL | Additional notes |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- Many-to-One with `auth_user`
- One-to-Many with `social_post` (optional)

**Indexes:**
- Index on `date_time` (DESC ordering)

---

### Table: `fitness_progresstracker`
**Description:** User progress tracking (weight, measurements).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Progress entry ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User |
| date | Date | NOT NULL | Progress date |
| weight_kg | Decimal(5,2) | NOT NULL | Weight in kg |
| waist_cm | Decimal(5,2) | NULL | Waist measurement (cm) |
| chest_cm | Decimal(5,2) | NULL | Chest measurement (cm) |
| arms_cm | Decimal(5,2) | NULL | Arms measurement (cm) |
| thighs_cm | Decimal(5,2) | NULL | Thighs measurement (cm) |
| progress_photo | ImageField | NULL | Progress photo |
| notes | Text | NULL | Notes |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Constraints:**
- UNIQUE(user_id, date)

**Relationships:**
- Many-to-One with `auth_user`

---

### Table: `fitness_connectedapp`
**Description:** Connected third-party fitness apps.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Connection ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User |
| app_name | Varchar(15) | NOT NULL | Choices: strava, fitbit, google_fit, apple_health, garmin |
| access_token | Text | NOT NULL | OAuth access token |
| refresh_token | Text | NULL | OAuth refresh token |
| token_expires_at | DateTime | NOT NULL | Token expiration |
| external_user_id | Varchar(100) | NULL | External app user ID |
| is_active | Boolean | NOT NULL, DEFAULT TRUE | Connection active status |
| connected_at | DateTime | NOT NULL, AUTO | Connection timestamp |
| last_sync_at | DateTime | NULL | Last sync timestamp |

**Constraints:**
- UNIQUE(user_id, app_name)

**Relationships:**
- Many-to-One with `auth_user`

---

## Nutrition Module

### Table: `nutrition_fooditem`
**Description:** Food items database with bilingual support.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Food item ID |
| name_bn | Varchar(200) | NOT NULL | Food name (Bengali) |
| name_en | Varchar(200) | NOT NULL | Food name (English) |
| category | Varchar(15) | NOT NULL | Choices: rice_grain, fish, meat, vegetables, fruits, dairy, snacks, street_food, sweets, beverages |
| is_bangladeshi_food | Boolean | NOT NULL, DEFAULT TRUE | Bangladeshi food flag |
| serving_size_info | Varchar(100) | NULL | Serving size info (English) |
| serving_size_info_bn | Varchar(100) | NULL | Serving size info (Bengali) |
| serving_size_grams | Decimal(7,2) | NOT NULL | Serving size in grams |
| calories | Decimal(7,2) | NOT NULL | Calories per serving |
| protein_g | Decimal(6,2) | NOT NULL | Protein (grams) per serving |
| carbs_g | Decimal(6,2) | NOT NULL | Carbohydrates (grams) per serving |
| fat_g | Decimal(6,2) | NOT NULL | Fat (grams) per serving |
| fiber_g | Decimal(6,2) | NOT NULL, DEFAULT 0 | Fiber (grams) per serving |
| sugar_g | Decimal(6,2) | NOT NULL, DEFAULT 0 | Sugar (grams) per serving |
| sodium_mg | Decimal(7,2) | NOT NULL, DEFAULT 0 | Sodium (mg) per serving |
| image | ImageField | NULL | Food image |
| description | Text | NULL | Food description |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- One-to-Many with `nutrition_foodlog`

---

### Table: `nutrition_foodlog`
**Description:** User food consumption logs.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Food log ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User |
| food_item_id | Integer | FOREIGN KEY → nutrition_fooditem.id, NOT NULL | Food item |
| quantity | Decimal(6,2) | NOT NULL, DEFAULT 1.0 | Quantity (servings) |
| meal_type | Varchar(10) | NOT NULL | Choices: breakfast, lunch, snacks, dinner |
| log_date | Date | NOT NULL | Log date |
| log_time | Time | NOT NULL, AUTO | Log time |
| notes | Varchar(200) | NULL | Notes |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Computed Properties:**
- `total_calories`: calories × quantity
- `total_protein`: protein_g × quantity
- `total_carbs`: carbs_g × quantity
- `total_fat`: fat_g × quantity

**Relationships:**
- Many-to-One with `auth_user`
- Many-to-One with `nutrition_fooditem`

---

### Table: `nutrition_usernutritiongoal`
**Description:** User nutrition goals/targets.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Goal ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, UNIQUE, NOT NULL | User |
| target_calories | Integer | NOT NULL | Target daily calories |
| target_protein_g | Decimal(6,2) | NOT NULL | Target protein (grams) |
| target_carbs_g | Decimal(6,2) | NOT NULL | Target carbs (grams) |
| target_fat_g | Decimal(6,2) | NOT NULL | Target fat (grams) |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- One-to-One with `auth_user`

---

### Table: `nutrition_recipe`
**Description:** User-created recipes.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Recipe ID |
| author_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Recipe author |
| title | Varchar(200) | NOT NULL | Recipe title |
| ingredients_text | Text | NOT NULL | Ingredients list |
| instructions_text | Text | NOT NULL | Cooking instructions |
| prep_time_minutes | Integer | NULL | Preparation time (minutes) |
| cook_time_minutes | Integer | NULL | Cooking time (minutes) |
| servings | Integer | NOT NULL, DEFAULT 1 | Number of servings |
| total_calories | Integer | NULL | Total calories |
| image | ImageField | NULL | Recipe image |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as author)

---

## Community Module

### Table: `community_communitygroup`
**Description:** Community groups.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Group ID |
| name | Varchar(200) | NOT NULL | Group name |
| description | Text | NULL | Group description |
| creator_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Group creator |
| group_type | Varchar(10) | NOT NULL, DEFAULT 'public' | Choices: public, private |
| cover_image | ImageField | NULL | Group cover image |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as creator)
- One-to-Many with `community_groupmember`
- One-to-Many with `community_challenge` (optional)

---

### Table: `community_groupmember`
**Description:** Group membership.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Membership ID |
| group_id | Integer | FOREIGN KEY → community_communitygroup.id, NOT NULL | Group |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Member |
| role | Varchar(10) | NOT NULL, DEFAULT 'member' | Choices: admin, moderator, member |
| joined_at | DateTime | NOT NULL, AUTO | Join timestamp |

**Constraints:**
- UNIQUE(group_id, user_id)

**Relationships:**
- Many-to-One with `community_communitygroup`
- Many-to-One with `auth_user`

---

### Table: `community_challenge`
**Description:** Fitness challenges.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Challenge ID |
| title | Varchar(200) | NOT NULL | Challenge title |
| description | Text | NULL | Challenge description |
| creator_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Challenge creator |
| challenge_type | Varchar(15) | NOT NULL, DEFAULT 'individual' | Choices: individual, group, platform_wide |
| goal_type | Varchar(15) | NOT NULL | Choices: steps, workouts, calories, weight_loss, distance |
| goal_value | Integer | NOT NULL | Target goal value |
| start_date | Date | NOT NULL | Challenge start date |
| end_date | Date | NOT NULL | Challenge end date |
| group_id | Integer | FOREIGN KEY → community_communitygroup.id, NULL | Related group (if group challenge) |
| image | ImageField | NULL | Challenge image |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as creator)
- Many-to-One with `community_communitygroup` (optional)
- One-to-Many with `community_challengeparticipant`

---

### Table: `community_challengeparticipant`
**Description:** Challenge participants and their progress.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Participant ID |
| challenge_id | Integer | FOREIGN KEY → community_challenge.id, NOT NULL | Challenge |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Participant |
| current_progress | Integer | NOT NULL, DEFAULT 0 | Current progress value |
| completed | Boolean | NOT NULL, DEFAULT FALSE | Completion status |
| joined_at | DateTime | NOT NULL, AUTO | Join timestamp |
| completed_at | DateTime | NULL | Completion timestamp |

**Constraints:**
- UNIQUE(challenge_id, user_id)

**Relationships:**
- Many-to-One with `community_challenge`
- Many-to-One with `auth_user`

---

## Gamification Module

### Table: `gamification_badge`
**Description:** Available badges/achievements.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Badge ID |
| name | Varchar(100) | NOT NULL | Badge name (English) |
| name_bn | Varchar(100) | NOT NULL | Badge name (Bengali) |
| description | Text | NULL | Badge description (English) |
| description_bn | Text | NULL | Badge description (Bengali) |
| icon_image_url | Varchar(255) | NULL | Badge icon URL |
| badge_type | Varchar(15) | NOT NULL | Choices: workout, weight_loss, streak, social, first_time, milestone |
| criteria_value | Integer | NULL | Criteria value for earning badge |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- One-to-Many with `gamification_userbadge`

---

### Table: `gamification_userbadge`
**Description:** User earned badges.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | User badge ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User |
| badge_id | Integer | FOREIGN KEY → gamification_badge.id, NOT NULL | Badge |
| earned_at | DateTime | NOT NULL, AUTO | Earned timestamp |

**Relationships:**
- Many-to-One with `auth_user`
- Many-to-One with `gamification_badge`

---

### Table: `gamification_activitystreak`
**Description:** User activity streaks.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Streak ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | User |
| streak_type | Varchar(10) | NOT NULL | Choices: workout, meal_log, login |
| current_streak_days | Integer | NOT NULL, DEFAULT 0 | Current streak in days |
| longest_streak_days | Integer | NOT NULL, DEFAULT 0 | Longest streak in days |
| last_activity_date | Date | NULL | Last activity date |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Constraints:**
- UNIQUE(user_id, streak_type)

**Relationships:**
- Many-to-One with `auth_user`

---

### Table: `gamification_userpoints`
**Description:** User points and level system.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Points ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, UNIQUE, NOT NULL | User |
| total_points | Integer | NOT NULL, DEFAULT 0 | Total accumulated points |
| level | Integer | NOT NULL, DEFAULT 1 | Current user level |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- One-to-One with `auth_user`

---

## Experts Module

### Table: `experts_expertprofile`
**Description:** Expert profiles (fitness trainers, nutritionists, etc.).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Expert profile ID |
| user_id | Integer | FOREIGN KEY → auth_user.id, UNIQUE, NOT NULL | Expert user |
| expert_type | Varchar(20) | NOT NULL | Choices: trainer, nutritionist, yoga_instructor, physiotherapist |
| title | Varchar(100) | NULL | Professional title |
| bio | Text | NULL | Expert biography |
| certifications | Text | NULL | Certifications |
| specializations | Varchar(500) | NULL | Specialization areas |
| experience_years | Integer | NOT NULL, DEFAULT 0 | Years of experience |
| location | Varchar(100) | NULL | Location |
| hourly_rate | Decimal(10,2) | NOT NULL, DEFAULT 0 | Hourly consultation rate |
| is_verified | Boolean | NOT NULL, DEFAULT FALSE | Verification status |
| rating | Decimal(3,2) | NOT NULL, DEFAULT 0.00 | Average rating |
| total_reviews | Integer | NOT NULL, DEFAULT 0 | Total number of reviews |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- One-to-One with `auth_user`
- One-to-Many with `experts_article`
- One-to-Many with `experts_booking` (as expert)

---

### Table: `experts_article`
**Description:** Expert articles/blog posts.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Article ID |
| author_id | Integer | FOREIGN KEY → experts_expertprofile.id, NOT NULL | Expert profile (author) |
| title | Varchar(300) | NOT NULL | Article title |
| content_body | Text | NOT NULL | Article content |
| category | Varchar(15) | NOT NULL | Choices: nutrition, workouts, health_tips, mental_health, lifestyle |
| tags | Varchar(500) | NULL | Article tags |
| featured_image | ImageField | NULL | Featured image |
| read_time_minutes | Integer | NULL | Estimated read time (minutes) |
| is_published | Boolean | NOT NULL, DEFAULT FALSE | Published status |
| views_count | Integer | NOT NULL, DEFAULT 0 | Number of views |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |
| published_at | DateTime | NULL | Publication timestamp |

**Relationships:**
- Many-to-One with `experts_expertprofile` (as author)

**Indexes:**
- Index on `created_at` (DESC ordering)

---

### Table: `experts_booking`
**Description:** Expert consultation bookings.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Booking ID |
| client_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Client user |
| expert_id | Integer | FOREIGN KEY → experts_expertprofile.id, NOT NULL | Expert profile |
| appointment_datetime | DateTime | NOT NULL | Appointment date and time |
| duration_minutes | Integer | NOT NULL, DEFAULT 60 | Duration in minutes |
| status | Varchar(10) | NOT NULL, DEFAULT 'pending' | Choices: pending, confirmed, completed, cancelled |
| payment_status | Varchar(10) | NOT NULL, DEFAULT 'pending' | Choices: pending, paid, refunded |
| payment_amount | Decimal(10,2) | NULL | Payment amount |
| meeting_link | URLField | NULL | Video meeting link |
| notes | Text | NULL | Booking notes |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |
| updated_at | DateTime | NOT NULL, AUTO | Last update timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as client)
- Many-to-One with `experts_expertprofile` (as expert)

---

## Notifications Module

### Table: `notifications_notification`
**Description:** User notifications.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | Notification ID |
| recipient_id | Integer | FOREIGN KEY → auth_user.id, NOT NULL | Notification recipient |
| sender_id | Integer | FOREIGN KEY → auth_user.id, NULL | Notification sender (if applicable) |
| notification_type | Varchar(20) | NOT NULL | Choices: like, comment, follow, challenge, workout_reminder, system |
| message | Varchar(500) | NOT NULL | Notification message |
| related_object_type | Varchar(50) | NULL | Related object type (e.g., 'post', 'comment') |
| related_object_id | Integer | NULL | Related object ID |
| is_read | Boolean | NOT NULL, DEFAULT FALSE | Read status |
| created_at | DateTime | NOT NULL, AUTO | Creation timestamp |

**Relationships:**
- Many-to-One with `auth_user` (as recipient)
- Many-to-One with `auth_user` (as sender, optional)

**Indexes:**
- Index on `created_at` (DESC ordering)

---

## Entity Relationship Diagram

```
┌─────────────────┐
│   auth_user     │
└────────┬────────┘
         │
         ├─────────────────────────────────────────────────────────────┐
         │                                                              │
         │                                                              │
    ┌────▼────────┐              ┌──────────────────┐              ┌──▼──────────────┐
    │user_profile │              │  social_post     │              │ fitness_workout │
    └─────────────┘              └────────┬─────────┘              └─────────────────┘
                                           │
                    ┌──────────────────────┼──────────────────────┐
                    │                      │                      │
              ┌─────▼─────┐        ┌──────▼──────┐       ┌──────▼──────┐
              │social_like │        │social_comment│       │social_follow│
              └───────────┘        └──────────────┘       └─────────────┘

┌─────────────────┐
│   auth_user     │
└────────┬────────┘
         │
         ├─────────────────────────────────────────────────────────────┐
         │                                                              │
    ┌────▼──────────────┐              ┌──────────────────┐       ┌────▼──────────────┐
    │fitness_activitylog│              │nutrition_foodlog │       │community_group    │
    └───────────────────┘              └──────────────────┘       └────────┬───────────┘
                                                                           │
                                                                      ┌────▼──────────────┐
                                                                      │community_challenge│
                                                                      └───────────────────┘
```

---

## Indexes and Constraints

### Primary Keys
All tables have an auto-incrementing integer `id` as the primary key.

### Foreign Keys
All foreign key relationships are enforced with CASCADE delete behavior unless specified otherwise.

### Unique Constraints
- `auth_user.email`: Unique email addresses
- `auth_user.username`: Unique usernames
- `users_userprofile.user_id`: One profile per user
- `social_follow(follower_id, following_id)`: No duplicate follows
- `social_like(user_id, post_id)`: One like per user per post
- `fitness_workoutplan(user_id, workout_id, day_of_week)`: One plan per workout per day
- `fitness_progresstracker(user_id, date)`: One progress entry per user per date
- `fitness_connectedapp(user_id, app_name)`: One connection per app per user
- `nutrition_usernutritiongoal.user_id`: One nutrition goal per user
- `community_groupmember(group_id, user_id)`: One membership per user per group
- `community_challengeparticipant(challenge_id, user_id)`: One participation per user per challenge
- `gamification_userbadge(user_id, badge_id)`: One badge per user
- `gamification_activitystreak(user_id, streak_type)`: One streak record per type per user
- `gamification_userpoints.user_id`: One points record per user
- `experts_expertprofile.user_id`: One expert profile per user

### Check Constraints
- `social_follow`: Prevents self-follow (follower_id ≠ following_id)

### Indexes
- `social_post.created_at`: DESC ordering for feed
- `social_comment.created_at`: ASC ordering for comments
- `fitness_activitylog.date_time`: DESC ordering for activity history
- `notifications_notification.created_at`: DESC ordering for notifications
- `notifications_notification.is_read`: For filtering unread notifications
- `experts_article.created_at`: DESC ordering for articles

---

## Database Configuration

**Default Database:** SQLite (development) / PostgreSQL (production)

**Character Encoding:** UTF-8

**Timezone:** UTC (stored), converted to user timezone in application layer

---

## Notes

1. **Image Fields**: All image fields use Django's ImageField, which stores paths relative to `MEDIA_ROOT`. Actual files are stored in the media directory.

2. **JSON Fields**: Used for flexible data storage:
   - `social_post.fitness_data`: Stores workout/meal/activity data
   - `fitness_activitylog.raw_data`: Stores raw activity data from external apps

3. **Computed Properties**: Some fields are computed at the application level:
   - `users_userprofile.bmi`: Calculated from height and weight
   - `users_userprofile.bmr`: Calculated using Mifflin-St Jeor equation
   - `nutrition_foodlog.total_calories`: Calculated from food item and quantity

4. **Soft Deletes**: Currently not implemented. All deletes are hard deletes with CASCADE.

5. **Audit Fields**: Most tables include `created_at` and `updated_at` timestamps for audit purposes.

---

**Document Version:** 1.0  
**Last Updated:** 2025-01-XX  
**Maintained By:** FitConnect Development Team

