"""
Health Gamification Service
Achievement systems, challenges, rewards, and social motivation for improved health outcomes
"""

from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
import asyncio
import logging
import json
import numpy as np
from uuid import uuid4

logger = logging.getLogger(__name__)

class ChallengeType(Enum):
    """Types of health challenges"""
    ACTIVITY = "activity"
    NUTRITION = "nutrition"
    SLEEP = "sleep"
    MEDICATION_ADHERENCE = "medication_adherence"
    PREVENTIVE_CARE = "preventive_care"
    MENTAL_HEALTH = "mental_health"
    SOCIAL_HEALTH = "social_health"
    LEARNING = "learning"
    HABIT_BUILDING = "habit_building"
    COMMUNITY = "community"

class DifficultyLevel(Enum):
    """Challenge difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    LEGENDARY = "legendary"

class RewardType(Enum):
    """Types of rewards"""
    POINTS = "points"
    BADGE = "badge"
    ACHIEVEMENT = "achievement"
    DISCOUNT = "discount"
    PREMIUM_FEATURE = "premium_feature"
    SOCIAL_RECOGNITION = "social_recognition"
    HEALTH_CREDIT = "health_credit"
    VIRTUAL_ITEM = "virtual_item"

class AchievementCategory(Enum):
    """Achievement categories"""
    FITNESS = "fitness"
    NUTRITION = "nutrition"
    WELLNESS = "wellness"
    CONSISTENCY = "consistency"
    IMPROVEMENT = "improvement"
    SOCIAL = "social"
    LEARNING = "learning"
    MILESTONE = "milestone"
    SPECIAL = "special"

@dataclass
class HealthChallenge:
    """Individual health challenge"""
    challenge_id: str
    title: str
    description: str
    challenge_type: ChallengeType
    difficulty: DifficultyLevel
    duration_days: int
    target_metric: str
    target_value: float
    current_progress: float = 0.0
    participants: List[str] = field(default_factory=list)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    rewards: List[Dict[str, Any]] = field(default_factory=list)
    is_team_challenge: bool = False
    created_by: str = "system"

@dataclass
class Achievement:
    """Health achievement/badge"""
    achievement_id: str
    name: str
    description: str
    category: AchievementCategory
    icon: str
    points_value: int
    rarity: str  # common, uncommon, rare, epic, legendary
    unlock_criteria: Dict[str, Any]
    unlocked_by: List[str] = field(default_factory=list)
    created_date: datetime = field(default_factory=datetime.utcnow)

@dataclass
class PlayerProfile:
    """Gamified player profile"""
    player_id: str
    patient_id: str
    display_name: str
    level: int = 1
    total_points: int = 0
    streak_days: int = 0
    achievements: List[str] = field(default_factory=list)
    active_challenges: List[str] = field(default_factory=list)
    completed_challenges: List[str] = field(default_factory=list)
    preferred_challenge_types: List[ChallengeType] = field(default_factory=list)
    social_connections: List[str] = field(default_factory=list)
    privacy_level: str = "friends"  # public, friends, private
    joined_date: datetime = field(default_factory=datetime.utcnow)

@dataclass
class HealthQuest:
    """Multi-stage health quest"""
    quest_id: str
    quest_name: str
    description: str
    storyline: str
    total_stages: int
    current_stage: int = 1
    stages: List[Dict[str, Any]] = field(default_factory=list)
    participants: List[str] = field(default_factory=list)
    estimated_duration: str = "4 weeks"
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    rewards: Dict[str, Any] = field(default_factory=dict)

class HealthGamification:
    """Comprehensive health gamification system"""
    
    def __init__(self):
        self.player_profiles: Dict[str, PlayerProfile] = {}
        self.active_challenges: Dict[str, HealthChallenge] = {}
        self.achievements: Dict[str, Achievement] = {}
        self.health_quests: Dict[str, HealthQuest] = {}
        self.leaderboards: Dict[str, List[Dict[str, Any]]] = {}
        
        # Gamification mechanics
        self.point_system = self._initialize_point_system()
        self.level_system = self._initialize_level_system()
        self.badge_system = self._initialize_badge_system()
        self.social_features = self._initialize_social_features()
        
        # Challenge templates
        self.challenge_templates = self._initialize_challenge_templates()
        self.quest_templates = self._initialize_quest_templates()
        
        # Motivation engine
        self.motivation_engine = self._initialize_motivation_engine()
    
    def _initialize_point_system(self) -> Dict[str, Dict[str, int]]:
        """Initialize point reward system"""
        return {
            "daily_activities": {
                "log_weight": 10,
                "log_meal": 15,
                "complete_workout": 25,
                "take_medication": 20,
                "sleep_goal_met": 20,
                "hydration_goal": 15,
                "mindfulness_session": 20
            },
            "weekly_goals": {
                "exercise_goal": 100,
                "nutrition_goal": 75,
                "sleep_consistency": 50,
                "medication_adherence": 100,
                "weight_loss_target": 150
            },
            "milestones": {
                "first_week_complete": 200,
                "30_day_streak": 500,
                "weight_loss_5lb": 300,
                "quit_smoking_week": 400,
                "blood_pressure_improvement": 250
            },
            "social_activities": {
                "share_achievement": 25,
                "encourage_friend": 15,
                "join_group_challenge": 50,
                "complete_team_goal": 100
            }
        }
    
    def _initialize_level_system(self) -> Dict[int, Dict[str, Any]]:
        """Initialize level progression system"""
        levels = {}
        
        for level in range(1, 101):  # 100 levels
            # Exponential point requirements
            required_points = int(100 * (level ** 1.5))
            
            # Level benefits
            benefits = []
            if level % 5 == 0:  # Every 5 levels
                benefits.append("New challenge unlock")
            if level % 10 == 0:  # Every 10 levels
                benefits.append("Premium feature access")
                benefits.append("Exclusive badge")
            if level % 25 == 0:  # Every 25 levels
                benefits.append("Health coach consultation")
                benefits.append("Advanced analytics")
            
            levels[level] = {
                "required_points": required_points,
                "title": self._get_level_title(level),
                "benefits": benefits,
                "unlock_features": self._get_level_features(level)
            }
        
        return levels
    
    def _get_level_title(self, level: int) -> str:
        """Get level title based on level"""
        if level < 10:
            return "Health Novice"
        elif level < 25:
            return "Wellness Enthusiast"
        elif level < 50:
            return "Health Champion"
        elif level < 75:
            return "Wellness Master"
        else:
            return "Health Legend"
    
    def _get_level_features(self, level: int) -> List[str]:
        """Get features unlocked at level"""
        features = []
        
        if level >= 5:
            features.append("Custom challenges")
        if level >= 10:
            features.append("Advanced statistics")
        if level >= 15:
            features.append("Social groups")
        if level >= 20:
            features.append("Health insights AI")
        if level >= 25:
            features.append("Premium rewards")
        if level >= 50:
            features.append("Health coach access")
        if level >= 75:
            features.append("Beta feature access")
        
        return features
    
    def _initialize_badge_system(self) -> Dict[str, Achievement]:
        """Initialize achievement badge system"""
        achievements = {}
        
        # Fitness achievements
        fitness_badges = [
            {
                "name": "First Steps",
                "description": "Complete your first workout",
                "category": AchievementCategory.FITNESS,
                "points": 50,
                "rarity": "common",
                "criteria": {"workouts_completed": 1}
            },
            {
                "name": "Week Warrior",
                "description": "Exercise 7 days in a row",
                "category": AchievementCategory.FITNESS,
                "points": 200,
                "rarity": "uncommon",
                "criteria": {"consecutive_workout_days": 7}
            },
            {
                "name": "Marathon Mindset",
                "description": "Complete 100 workouts",
                "category": AchievementCategory.FITNESS,
                "points": 1000,
                "rarity": "epic",
                "criteria": {"total_workouts": 100}
            }
        ]
        
        # Nutrition achievements
        nutrition_badges = [
            {
                "name": "Healthy Choice",
                "description": "Log your first healthy meal",
                "category": AchievementCategory.NUTRITION,
                "points": 25,
                "rarity": "common",
                "criteria": {"healthy_meals_logged": 1}
            },
            {
                "name": "Nutrition Ninja",
                "description": "Meet daily nutrition goals for 30 days",
                "category": AchievementCategory.NUTRITION,
                "points": 500,
                "rarity": "rare",
                "criteria": {"nutrition_goal_streak": 30}
            }
        ]
        
        # Consistency achievements
        consistency_badges = [
            {
                "name": "Steady Eddie",
                "description": "Maintain a 30-day health tracking streak",
                "category": AchievementCategory.CONSISTENCY,
                "points": 300,
                "rarity": "uncommon",
                "criteria": {"tracking_streak": 30}
            },
            {
                "name": "Year of Health",
                "description": "Complete 365 days of health tracking",
                "category": AchievementCategory.CONSISTENCY,
                "points": 5000,
                "rarity": "legendary",
                "criteria": {"tracking_streak": 365}
            }
        ]
        
        all_badges = fitness_badges + nutrition_badges + consistency_badges
        
        for badge_data in all_badges:
            achievement_id = str(uuid4())
            achievement = Achievement(
                achievement_id=achievement_id,
                name=badge_data["name"],
                description=badge_data["description"],
                category=badge_data["category"],
                icon=f"icon_{badge_data['name'].lower().replace(' ', '_')}",
                points_value=badge_data["points"],
                rarity=badge_data["rarity"],
                unlock_criteria=badge_data["criteria"]
            )
            achievements[achievement_id] = achievement
        
        return achievements
    
    def _initialize_social_features(self) -> Dict[str, Any]:
        """Initialize social gamification features"""
        return {
            "friend_system": {
                "max_friends": 100,
                "friend_bonuses": {"shared_challenge": 1.2, "mutual_encouragement": 1.1}
            },
            "group_challenges": {
                "max_group_size": 20,
                "group_multipliers": {"team_completion": 1.5, "group_achievement": 2.0}
            },
            "leaderboards": {
                "types": ["weekly_points", "monthly_streaks", "challenge_completion", "weight_loss"],
                "privacy_options": ["public", "friends_only", "private"]
            },
            "social_sharing": {
                "shareable_content": ["achievements", "milestones", "progress", "challenges"],
                "platforms": ["internal", "facebook", "twitter", "instagram"]
            }
        }
    
    def _initialize_challenge_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize challenge template library"""
        return {
            "step_challenge": {
                "title": "Step It Up!",
                "description": "Walk {target} steps per day for {duration} days",
                "type": ChallengeType.ACTIVITY,
                "difficulty_variants": {
                    DifficultyLevel.BEGINNER: {"target": 5000, "duration": 7},
                    DifficultyLevel.INTERMEDIATE: {"target": 8000, "duration": 14},
                    DifficultyLevel.ADVANCED: {"target": 12000, "duration": 21},
                    DifficultyLevel.EXPERT: {"target": 15000, "duration": 30}
                }
            },
            "hydration_challenge": {
                "title": "Hydration Station",
                "description": "Drink {target} glasses of water daily for {duration} days",
                "type": ChallengeType.NUTRITION,
                "difficulty_variants": {
                    DifficultyLevel.BEGINNER: {"target": 6, "duration": 7},
                    DifficultyLevel.INTERMEDIATE: {"target": 8, "duration": 14},
                    DifficultyLevel.ADVANCED: {"target": 10, "duration": 21}
                }
            },
            "sleep_consistency": {
                "title": "Sleep Champion",
                "description": "Get {target} hours of sleep for {duration} consecutive nights",
                "type": ChallengeType.SLEEP,
                "difficulty_variants": {
                    DifficultyLevel.BEGINNER: {"target": 7, "duration": 7},
                    DifficultyLevel.INTERMEDIATE: {"target": 8, "duration": 14},
                    DifficultyLevel.ADVANCED: {"target": 8, "duration": 30}
                }
            },
            "medication_adherence": {
                "title": "Med Perfect",
                "description": "Take all prescribed medications on time for {duration} days",
                "type": ChallengeType.MEDICATION_ADHERENCE,
                "difficulty_variants": {
                    DifficultyLevel.INTERMEDIATE: {"target": 100, "duration": 14},
                    DifficultyLevel.ADVANCED: {"target": 100, "duration": 30}
                }
            },
            "mindfulness_journey": {
                "title": "Mindful Moments",
                "description": "Practice mindfulness for {target} minutes daily for {duration} days",
                "type": ChallengeType.MENTAL_HEALTH,
                "difficulty_variants": {
                    DifficultyLevel.BEGINNER: {"target": 5, "duration": 7},
                    DifficultyLevel.INTERMEDIATE: {"target": 10, "duration": 14},
                    DifficultyLevel.ADVANCED: {"target": 20, "duration": 21}
                }
            }
        }
    
    def _initialize_quest_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize health quest templates"""
        return {
            "weight_loss_journey": {
                "name": "The Great Weight Quest",
                "description": "Embark on a comprehensive weight loss adventure",
                "storyline": "Join the heroes on their quest to achieve their ideal weight through healthy choices and consistent effort",
                "stages": [
                    {"stage": 1, "title": "Foundation Setting", "goal": "Establish healthy habits", "duration": "1 week"},
                    {"stage": 2, "title": "Momentum Building", "goal": "Increase activity level", "duration": "2 weeks"},
                    {"stage": 3, "title": "Nutrition Mastery", "goal": "Perfect meal planning", "duration": "2 weeks"},
                    {"stage": 4, "title": "Consistency Challenge", "goal": "Maintain all habits", "duration": "3 weeks"},
                    {"stage": 5, "title": "Final Push", "goal": "Reach weight goal", "duration": "2 weeks"}
                ],
                "total_duration": "10 weeks",
                "rewards": {"completion": 2000, "stage_bonus": 200}
            },
            "diabetes_management": {
                "name": "Glucose Guardian Saga",
                "description": "Master diabetes management through gamified learning",
                "storyline": "Become a guardian of your glucose levels and protect your health kingdom",
                "stages": [
                    {"stage": 1, "title": "Knowledge Quest", "goal": "Learn diabetes basics", "duration": "1 week"},
                    {"stage": 2, "title": "Monitoring Mission", "goal": "Establish glucose tracking", "duration": "1 week"},
                    {"stage": 3, "title": "Nutrition Navigation", "goal": "Master carb counting", "duration": "2 weeks"},
                    {"stage": 4, "title": "Activity Adventure", "goal": "Exercise routine", "duration": "2 weeks"},
                    {"stage": 5, "title": "Lifestyle Legend", "goal": "Integrate all skills", "duration": "2 weeks"}
                ],
                "total_duration": "8 weeks",
                "rewards": {"completion": 3000, "stage_bonus": 300}
            }
        }
    
    def _initialize_motivation_engine(self) -> Dict[str, Any]:
        """Initialize AI motivation and personalization engine"""
        return {
            "motivation_triggers": {
                "streak_break": "Don't let your streak die! You're {streak} days strong!",
                "plateau": "Try a new challenge to break through your plateau!",
                "near_achievement": "You're only {remaining} points from your next badge!",
                "social_comparison": "Your friend {friend} just completed a challenge!"
            },
            "personalization_factors": [
                "past_performance", "preferred_activities", "time_of_day", 
                "social_motivation", "achievement_orientation", "health_goals"
            ],
            "adaptive_difficulty": {
                "success_rate_target": 0.7,  # 70% success rate
                "adjustment_frequency": "weekly",
                "factors": ["completion_rate", "engagement_time", "user_feedback"]
            }
        }
    
    async def create_player_profile(
        self,
        patient_id: str,
        display_name: str,
        health_goals: List[str],
        preferences: Dict[str, Any]
    ) -> PlayerProfile:
        """Create gamified player profile"""
        try:
            player_id = str(uuid4())
            
            # Determine preferred challenge types from health goals
            preferred_challenges = await self._map_goals_to_challenges(health_goals)
            
            # Create player profile
            player_profile = PlayerProfile(
                player_id=player_id,
                patient_id=patient_id,
                display_name=display_name,
                preferred_challenge_types=preferred_challenges,
                privacy_level=preferences.get("privacy_level", "friends")
            )
            
            # Store profile
            self.player_profiles[player_id] = player_profile
            
            # Generate personalized welcome challenges
            welcome_challenges = await self._generate_welcome_challenges(player_profile)
            
            logger.info(f"Player profile created: {player_id}")
            return player_profile
            
        except Exception as e:
            logger.error(f"Failed to create player profile: {e}")
            raise
    
    async def _map_goals_to_challenges(self, health_goals: List[str]) -> List[ChallengeType]:
        """Map health goals to preferred challenge types"""
        goal_mapping = {
            "weight_loss": [ChallengeType.ACTIVITY, ChallengeType.NUTRITION],
            "fitness": [ChallengeType.ACTIVITY],
            "nutrition": [ChallengeType.NUTRITION],
            "sleep": [ChallengeType.SLEEP],
            "stress_management": [ChallengeType.MENTAL_HEALTH],
            "medication_adherence": [ChallengeType.MEDICATION_ADHERENCE],
            "preventive_care": [ChallengeType.PREVENTIVE_CARE]
        }
        
        preferred_challenges = []
        for goal in health_goals:
            goal_lower = goal.lower()
            for mapped_goal, challenges in goal_mapping.items():
                if mapped_goal in goal_lower:
                    preferred_challenges.extend(challenges)
        
        return list(set(preferred_challenges))  # Remove duplicates
    
    async def create_personalized_challenge(
        self,
        player_id: str,
        challenge_template: str,
        difficulty: DifficultyLevel,
        customizations: Optional[Dict[str, Any]] = None
    ) -> HealthChallenge:
        """Create personalized health challenge"""
        try:
            challenge_id = str(uuid4())
            
            # Get template
            template = self.challenge_templates.get(challenge_template)
            if not template:
                raise ValueError(f"Challenge template not found: {challenge_template}")
            
            # Get difficulty parameters
            difficulty_params = template["difficulty_variants"][difficulty]
            
            # Apply customizations
            if customizations:
                difficulty_params.update(customizations)
            
            # Create challenge
            challenge = HealthChallenge(
                challenge_id=challenge_id,
                title=template["title"].format(**difficulty_params),
                description=template["description"].format(**difficulty_params),
                challenge_type=template["type"],
                difficulty=difficulty,
                duration_days=difficulty_params["duration"],
                target_metric=template.get("metric", "completion"),
                target_value=difficulty_params["target"],
                participants=[player_id],
                rewards=await self._calculate_challenge_rewards(difficulty, template["type"])
            )
            
            # Store challenge
            self.active_challenges[challenge_id] = challenge
            
            # Add to player's active challenges
            if player_id in self.player_profiles:
                self.player_profiles[player_id].active_challenges.append(challenge_id)
            
            logger.info(f"Personalized challenge created: {challenge_id}")
            return challenge
            
        except Exception as e:
            logger.error(f"Failed to create personalized challenge: {e}")
            raise
    
    async def _calculate_challenge_rewards(
        self, 
        difficulty: DifficultyLevel, 
        challenge_type: ChallengeType
    ) -> List[Dict[str, Any]]:
        """Calculate rewards for challenge based on difficulty and type"""
        
        base_points = {
            DifficultyLevel.BEGINNER: 100,
            DifficultyLevel.INTERMEDIATE: 250,
            DifficultyLevel.ADVANCED: 500,
            DifficultyLevel.EXPERT: 1000,
            DifficultyLevel.LEGENDARY: 2500
        }
        
        type_multipliers = {
            ChallengeType.ACTIVITY: 1.0,
            ChallengeType.NUTRITION: 1.2,
            ChallengeType.SLEEP: 1.1,
            ChallengeType.MEDICATION_ADHERENCE: 1.5,
            ChallengeType.MENTAL_HEALTH: 1.3,
            ChallengeType.PREVENTIVE_CARE: 1.4
        }
        
        points = int(base_points[difficulty] * type_multipliers.get(challenge_type, 1.0))
        
        rewards = [
            {"type": RewardType.POINTS.value, "value": points, "description": f"{points} health points"}
        ]
        
        # Add badges for higher difficulties
        if difficulty in [DifficultyLevel.ADVANCED, DifficultyLevel.EXPERT, DifficultyLevel.LEGENDARY]:
            rewards.append({
                "type": RewardType.BADGE.value,
                "value": f"{difficulty.value}_{challenge_type.value}_master",
                "description": f"{difficulty.value.title()} {challenge_type.value.title()} Master Badge"
            })
        
        return rewards
    
    async def update_challenge_progress(
        self,
        player_id: str,
        challenge_id: str,
        progress_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update challenge progress and check for completion"""
        try:
            # Get challenge
            challenge = self.active_challenges.get(challenge_id)
            if not challenge:
                raise ValueError(f"Challenge not found: {challenge_id}")
            
            # Calculate progress
            new_progress = await self._calculate_progress(challenge, progress_data)
            challenge.current_progress = new_progress
            
            # Check for completion
            is_completed = new_progress >= challenge.target_value
            
            result = {
                "challenge_id": challenge_id,
                "current_progress": new_progress,
                "target_value": challenge.target_value,
                "completion_percentage": min(100, (new_progress / challenge.target_value) * 100),
                "is_completed": is_completed
            }
            
            if is_completed:
                # Award rewards
                rewards_awarded = await self._award_challenge_rewards(player_id, challenge)
                result["rewards_awarded"] = rewards_awarded
                
                # Move to completed challenges
                player = self.player_profiles.get(player_id)
                if player:
                    if challenge_id in player.active_challenges:
                        player.active_challenges.remove(challenge_id)
                    player.completed_challenges.append(challenge_id)
                
                # Check for achievements
                new_achievements = await self._check_achievements(player_id)
                result["new_achievements"] = new_achievements
                
                logger.info(f"Challenge completed: {challenge_id} by player {player_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to update challenge progress: {e}")
            raise
    
    async def _calculate_progress(
        self, 
        challenge: HealthChallenge, 
        progress_data: Dict[str, Any]
    ) -> float:
        """Calculate challenge progress from data"""
        
        if challenge.challenge_type == ChallengeType.ACTIVITY:
            return progress_data.get("steps_today", 0)
        elif challenge.challenge_type == ChallengeType.NUTRITION:
            return progress_data.get("glasses_water", 0)
        elif challenge.challenge_type == ChallengeType.SLEEP:
            return progress_data.get("sleep_hours", 0)
        elif challenge.challenge_type == ChallengeType.MEDICATION_ADHERENCE:
            return progress_data.get("medications_taken", 0)
        else:
            return progress_data.get("progress", 0)
    
    async def _award_challenge_rewards(
        self, 
        player_id: str, 
        challenge: HealthChallenge
    ) -> List[Dict[str, Any]]:
        """Award rewards for completed challenge"""
        
        player = self.player_profiles.get(player_id)
        if not player:
            return []
        
        awarded_rewards = []
        
        for reward in challenge.rewards:
            if reward["type"] == RewardType.POINTS.value:
                player.total_points += reward["value"]
                awarded_rewards.append(reward)
            
            elif reward["type"] == RewardType.BADGE.value:
                # Add badge/achievement logic here
                awarded_rewards.append(reward)
        
        # Update level based on points
        await self._update_player_level(player)
        
        return awarded_rewards
    
    async def _update_player_level(self, player: PlayerProfile):
        """Update player level based on total points"""
        
        current_level = player.level
        
        # Find appropriate level
        for level, requirements in self.level_system.items():
            if player.total_points >= requirements["required_points"]:
                player.level = max(player.level, level)
        
        # Check if level increased
        if player.level > current_level:
            logger.info(f"Player {player.player_id} leveled up to {player.level}")
    
    async def create_health_quest(
        self,
        quest_template: str,
        participants: List[str],
        customizations: Optional[Dict[str, Any]] = None
    ) -> HealthQuest:
        """Create multi-stage health quest"""
        try:
            quest_id = str(uuid4())
            
            # Get template
            template = self.quest_templates.get(quest_template)
            if not template:
                raise ValueError(f"Quest template not found: {quest_template}")
            
            # Create quest
            quest = HealthQuest(
                quest_id=quest_id,
                quest_name=template["name"],
                description=template["description"],
                storyline=template["storyline"],
                total_stages=len(template["stages"]),
                stages=template["stages"],
                participants=participants,
                estimated_duration=template["total_duration"],
                rewards=template["rewards"]
            )
            
            # Apply customizations
            if customizations:
                quest.estimated_duration = customizations.get("duration", quest.estimated_duration)
                quest.difficulty = customizations.get("difficulty", quest.difficulty)
            
            # Store quest
            self.health_quests[quest_id] = quest
            
            logger.info(f"Health quest created: {quest_id}")
            return quest
            
        except Exception as e:
            logger.error(f"Failed to create health quest: {e}")
            raise
    
    async def generate_leaderboards(
        self,
        leaderboard_type: str,
        time_period: str = "weekly",
        player_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate leaderboards for gamification"""
        try:
            leaderboard_data = {
                "type": leaderboard_type,
                "time_period": time_period,
                "generated_at": datetime.utcnow().isoformat(),
                "rankings": []
            }
            
            # Get all players
            players = list(self.player_profiles.values())
            
            # Sort based on leaderboard type
            if leaderboard_type == "points":
                players.sort(key=lambda p: p.total_points, reverse=True)
            elif leaderboard_type == "streak":
                players.sort(key=lambda p: p.streak_days, reverse=True)
            elif leaderboard_type == "achievements":
                players.sort(key=lambda p: len(p.achievements), reverse=True)
            elif leaderboard_type == "challenges":
                players.sort(key=lambda p: len(p.completed_challenges), reverse=True)
            
            # Create rankings (top 20)
            for i, player in enumerate(players[:20]):
                ranking_data = {
                    "rank": i + 1,
                    "player_id": player.player_id,
                    "display_name": player.display_name,
                    "level": player.level,
                    "value": self._get_leaderboard_value(player, leaderboard_type)
                }
                
                # Highlight current player
                if player_id and player.player_id == player_id:
                    ranking_data["is_current_player"] = True
                
                leaderboard_data["rankings"].append(ranking_data)
            
            # Add current player's position if not in top 20
            if player_id:
                current_player_rank = self._find_player_rank(players, player_id)
                if current_player_rank > 20:
                    current_player = next(p for p in players if p.player_id == player_id)
                    leaderboard_data["current_player_rank"] = {
                        "rank": current_player_rank,
                        "player_id": current_player.player_id,
                        "display_name": current_player.display_name,
                        "level": current_player.level,
                        "value": self._get_leaderboard_value(current_player, leaderboard_type)
                    }
            
            return leaderboard_data
            
        except Exception as e:
            logger.error(f"Failed to generate leaderboards: {e}")
            raise
    
    def _get_leaderboard_value(self, player: PlayerProfile, leaderboard_type: str) -> int:
        """Get value for leaderboard ranking"""
        if leaderboard_type == "points":
            return player.total_points
        elif leaderboard_type == "streak":
            return player.streak_days
        elif leaderboard_type == "achievements":
            return len(player.achievements)
        elif leaderboard_type == "challenges":
            return len(player.completed_challenges)
        else:
            return 0
    
    def _find_player_rank(self, sorted_players: List[PlayerProfile], player_id: str) -> int:
        """Find player's rank in sorted list"""
        for i, player in enumerate(sorted_players):
            if player.player_id == player_id:
                return i + 1
        return len(sorted_players) + 1

    # Additional helper methods
    async def _generate_welcome_challenges(self, player: PlayerProfile) -> List[HealthChallenge]: return []
    async def _check_achievements(self, player_id: str) -> List[Achievement]: return []

# Global service instance
health_gamification = HealthGamification() 