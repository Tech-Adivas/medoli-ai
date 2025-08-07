import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Progress, Badge, useToast, Divider, SimpleGrid, Flex, Avatar, AvatarGroup, Stat, StatLabel, StatNumber, StatHelpText, StatArrow
} from '@chakra-ui/react';
import { FaTrophy, FaMedal, FaStar, FaUsers, FaChartLine, FaCheckCircle, FaExclamationTriangle, FaGift, FaHeart, FaRunning, FaAppleAlt, FaBed, FaDumbbell } from 'react-icons/fa';

interface Achievement {
  achievement_id: string;
  name: string;
  description: string;
  icon: string;
  points: number;
  unlocked: boolean;
  unlocked_date?: string;
  category: string;
}

interface Challenge {
  challenge_id: string;
  name: string;
  description: string;
  duration: number;
  target: number;
  current_progress: number;
  reward_points: number;
  status: 'active' | 'completed' | 'failed';
  end_date: string;
}

interface LeaderboardEntry {
  user_id: string;
  name: string;
  avatar: string;
  points: number;
  rank: number;
  achievements: number;
  streak: number;
}

interface HealthQuest {
  quest_id: string;
  title: string;
  description: string;
  type: 'daily' | 'weekly' | 'monthly';
  difficulty: 'easy' | 'medium' | 'hard';
  reward_points: number;
  progress: number;
  target: number;
  status: 'active' | 'completed';
}

export const HealthGamification: React.FC = () => {
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [challenges, setChallenges] = useState<Challenge[]>([]);
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [healthQuests, setHealthQuests] = useState<HealthQuest[]>([]);
  const [userStats, setUserStats] = useState({
    totalPoints: 1250,
    level: 8,
    rank: 3,
    achievements: 12,
    streak: 7
  });
  const [isLoading, setIsLoading] = useState(false);
  const toast = useToast();

  const createChallenge = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const challenge: Challenge = {
        challenge_id: `challenge_${Date.now()}`,
        name: '30-Day Fitness Challenge',
        description: 'Complete 30 days of consistent exercise',
        duration: 30,
        target: 30,
        current_progress: 0,
        reward_points: 500,
        status: 'active',
        end_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString()
      };
      
      setChallenges([...challenges, challenge]);
      
      toast({
        title: 'Challenge Created',
        description: 'New fitness challenge started!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to create challenge',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const unlockAchievement = async (achievementId: string) => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setAchievements(achievements.map(achievement => 
        achievement.achievement_id === achievementId 
          ? { ...achievement, unlocked: true, unlocked_date: new Date().toISOString() }
          : achievement
      ));
      
      setUserStats({
        ...userStats,
        totalPoints: userStats.totalPoints + 100,
        achievements: userStats.achievements + 1
      });
      
      toast({
        title: 'Achievement Unlocked!',
        description: 'Congratulations on your new achievement!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to unlock achievement',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  const completeQuest = async (questId: string) => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1200));
      
      setHealthQuests(healthQuests.map(quest => 
        quest.quest_id === questId 
          ? { ...quest, status: 'completed', progress: quest.target }
          : quest
      ));
      
      setUserStats({
        ...userStats,
        totalPoints: userStats.totalPoints + 50
      });
      
      toast({
        title: 'Quest Completed!',
        description: 'Great job completing your health quest!',
        status: 'success',
        duration: 3000,
        isClosable: true,
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to complete quest',
        status: 'error',
        duration: 3000,
        isClosable: true,
      });
    } finally {
      setIsLoading(false);
    }
  };

  // Initialize sample data
  React.useEffect(() => {
    const sampleAchievements: Achievement[] = [
      {
        achievement_id: 'ach_1',
        name: 'First Steps',
        description: 'Complete your first health goal',
        icon: 'FaStar',
        points: 100,
        unlocked: true,
        unlocked_date: '2024-01-15',
        category: 'beginner'
      },
      {
        achievement_id: 'ach_2',
        name: 'Fitness Enthusiast',
        description: 'Exercise for 7 consecutive days',
        icon: 'FaRunning',
        points: 200,
        unlocked: true,
        unlocked_date: '2024-01-20',
        category: 'fitness'
      },
      {
        achievement_id: 'ach_3',
        name: 'Healthy Eater',
        description: 'Log meals for 30 days',
        icon: 'FaAppleAlt',
        points: 300,
        unlocked: false,
        category: 'nutrition'
      },
      {
        achievement_id: 'ach_4',
        name: 'Sleep Master',
        description: 'Maintain good sleep for 14 days',
        icon: 'FaBed',
        points: 250,
        unlocked: false,
        category: 'wellness'
      }
    ];

    const sampleChallenges: Challenge[] = [
      {
        challenge_id: 'ch_1',
        name: '7-Day Water Challenge',
        description: 'Drink 8 glasses of water daily',
        duration: 7,
        target: 7,
        current_progress: 5,
        reward_points: 200,
        status: 'active',
        end_date: new Date(Date.now() + 2 * 24 * 60 * 60 * 1000).toISOString()
      }
    ];

    const sampleLeaderboard: LeaderboardEntry[] = [
      { user_id: '1', name: 'John Doe', avatar: '👨‍⚕️', points: 2500, rank: 1, achievements: 15, streak: 12 },
      { user_id: '2', name: 'Jane Smith', avatar: '👩‍⚕️', points: 2200, rank: 2, achievements: 13, streak: 10 },
      { user_id: '3', name: 'You', avatar: '👤', points: 1250, rank: 3, achievements: 12, streak: 7 },
      { user_id: '4', name: 'Mike Johnson', avatar: '👨‍💼', points: 1100, rank: 4, achievements: 10, streak: 5 }
    ];

    const sampleQuests: HealthQuest[] = [
      {
        quest_id: 'q_1',
        title: 'Daily Exercise',
        description: 'Complete 30 minutes of exercise',
        type: 'daily',
        difficulty: 'easy',
        reward_points: 50,
        progress: 25,
        target: 30,
        status: 'active'
      },
      {
        quest_id: 'q_2',
        title: 'Weekly Nutrition',
        description: 'Log all meals for 7 days',
        type: 'weekly',
        difficulty: 'medium',
        reward_points: 150,
        progress: 5,
        target: 7,
        status: 'active'
      }
    ];

    setAchievements(sampleAchievements);
    setChallenges(sampleChallenges);
    setLeaderboard(sampleLeaderboard);
    setHealthQuests(sampleQuests);
  }, []);

  return (
    <Box p={6} bg="gray.50" minH="100vh">
      <VStack spacing={6} align="stretch">
        {/* Header */}
        <Card>
          <CardBody>
            <HStack spacing={4} align="center">
              <Box p={3} bg="yellow.100" borderRadius="full">
                <FaTrophy size={24} color="#D69E2E" />
              </Box>
              <VStack align="start" spacing={1}>
                <Heading size="lg" color="yellow.600">Health Gamification</Heading>
                <Text color="gray.600">Achievements, challenges, and rewards for healthy living</Text>
              </VStack>
            </HStack>
          </CardBody>
        </Card>

        {/* User Stats */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="yellow.600">Your Progress</Heading>
              
              <SimpleGrid columns={{ base: 2, md: 4 }} spacing={4}>
                <Stat>
                  <StatLabel>Total Points</StatLabel>
                  <StatNumber color="yellow.600">{userStats.totalPoints}</StatNumber>
                  <StatHelpText>
                    <StatArrow type="increase" />
                    23.36%
                  </StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>Level</StatLabel>
                  <StatNumber color="blue.600">{userStats.level}</StatNumber>
                  <StatHelpText>Next: {userStats.level + 1}</StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>Rank</StatLabel>
                  <StatNumber color="green.600">#{userStats.rank}</StatNumber>
                  <StatHelpText>Top 10%</StatHelpText>
                </Stat>
                
                <Stat>
                  <StatLabel>Streak</StatLabel>
                  <StatNumber color="red.600">{userStats.streak}</StatNumber>
                  <StatHelpText>days active</StatHelpText>
                </Stat>
              </SimpleGrid>
              
              <Progress value={(userStats.totalPoints % 1000) / 10} colorScheme="yellow" size="lg" />
              <Text fontSize="sm" textAlign="center">Progress to next level: {userStats.totalPoints % 1000}/1000</Text>
            </VStack>
          </CardBody>
        </Card>

        <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
          {/* Achievements */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="yellow.600">Achievements</Heading>
                  <Badge colorScheme="yellow">{userStats.achievements} Unlocked</Badge>
                </HStack>

                <VStack spacing={3} align="stretch">
                  {achievements.map(achievement => (
                    <Card key={achievement.achievement_id} 
                          bg={achievement.unlocked ? 'yellow.50' : 'gray.50'} 
                          border="1px solid" 
                          borderColor={achievement.unlocked ? 'yellow.200' : 'gray.200'}>
                      <CardBody p={3}>
                        <HStack spacing={3} align="center">
                          <Box p={2} bg={achievement.unlocked ? 'yellow.100' : 'gray.100'} borderRadius="full">
                            <FaStar size={20} color={achievement.unlocked ? '#D69E2E' : '#CBD5E0'} />
                          </Box>
                          
                          <VStack align="start" spacing={1} flex={1}>
                            <HStack justify="space-between" w="full">
                              <Text fontWeight="bold">{achievement.name}</Text>
                              <Badge colorScheme={achievement.unlocked ? 'green' : 'gray'} size="sm">
                                {achievement.points} pts
                              </Badge>
                            </HStack>
                            <Text fontSize="sm" color="gray.600">{achievement.description}</Text>
                            {achievement.unlocked && (
                              <Text fontSize="xs" color="green.600">
                                Unlocked: {new Date(achievement.unlocked_date!).toLocaleDateString()}
                              </Text>
                            )}
                          </VStack>
                          
                          {!achievement.unlocked && (
                            <Button size="sm" colorScheme="yellow" onClick={() => unlockAchievement(achievement.achievement_id)}>
                              Unlock
                            </Button>
                          )}
                        </HStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>

          {/* Challenges */}
          <Card>
            <CardBody>
              <VStack spacing={4} align="stretch">
                <HStack justify="space-between">
                  <Heading size="md" color="yellow.600">Active Challenges</Heading>
                  <Button 
                    colorScheme="yellow" 
                    size="sm"
                    onClick={createChallenge}
                    isLoading={isLoading}
                    leftIcon={<FaMedal />}
                  >
                    New Challenge
                  </Button>
                </HStack>

                <VStack spacing={3} align="stretch">
                  {challenges.map(challenge => (
                    <Card key={challenge.challenge_id} bg="orange.50" border="1px solid" borderColor="orange.200">
                      <CardBody p={3}>
                        <VStack spacing={3} align="stretch">
                          <HStack justify="space-between">
                            <Text fontWeight="bold">{challenge.name}</Text>
                            <Badge colorScheme="orange">{challenge.reward_points} pts</Badge>
                          </HStack>
                          
                          <Text fontSize="sm" color="gray.600">{challenge.description}</Text>
                          
                          <VStack spacing={1} align="stretch">
                            <HStack justify="space-between">
                              <Text fontSize="sm">Progress</Text>
                              <Text fontSize="sm">{challenge.current_progress}/{challenge.target}</Text>
                            </HStack>
                            <Progress value={(challenge.current_progress / challenge.target) * 100} colorScheme="orange" />
                          </VStack>
                          
                          <HStack justify="space-between">
                            <Text fontSize="sm">Days Left</Text>
                            <Text fontSize="sm">
                              {Math.ceil((new Date(challenge.end_date).getTime() - Date.now()) / (1000 * 60 * 60 * 24))}
                            </Text>
                          </HStack>
                          
                          <Button size="sm" colorScheme="orange" variant="outline" leftIcon={<FaChartLine />}>
                            Update Progress
                          </Button>
                        </VStack>
                      </CardBody>
                    </Card>
                  ))}
                </VStack>
              </VStack>
            </CardBody>
          </Card>
        </SimpleGrid>

        {/* Health Quests */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="yellow.600">Health Quests</Heading>
              
              <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={4}>
                {healthQuests.map(quest => (
                  <Card key={quest.quest_id} bg="green.50" border="1px solid" borderColor="green.200">
                    <CardBody>
                      <VStack spacing={3} align="stretch">
                        <HStack justify="space-between">
                          <Text fontWeight="bold">{quest.title}</Text>
                          <Badge colorScheme={quest.difficulty === 'easy' ? 'green' : quest.difficulty === 'medium' ? 'orange' : 'red'}>
                            {quest.difficulty}
                          </Badge>
                        </HStack>
                        
                        <Text fontSize="sm" color="gray.600">{quest.description}</Text>
                        
                        <VStack spacing={1} align="stretch">
                          <HStack justify="space-between">
                            <Text fontSize="sm">Progress</Text>
                            <Text fontSize="sm">{quest.progress}/{quest.target}</Text>
                          </HStack>
                          <Progress value={(quest.progress / quest.target) * 100} colorScheme="green" />
                        </VStack>
                        
                        <HStack justify="space-between">
                          <Badge colorScheme="purple">{quest.type}</Badge>
                          <Text fontSize="sm" fontWeight="bold">{quest.reward_points} pts</Text>
                        </HStack>
                        
                        {quest.status === 'active' && (
                          <Button size="sm" colorScheme="green" onClick={() => completeQuest(quest.quest_id)}>
                            Complete
                          </Button>
                        )}
                        
                        {quest.status === 'completed' && (
                          <Badge colorScheme="green" textAlign="center">Completed!</Badge>
                        )}
                      </VStack>
                    </CardBody>
                  </Card>
                ))}
              </SimpleGrid>
            </VStack>
          </CardBody>
        </Card>

        {/* Leaderboard */}
        <Card>
          <CardBody>
            <VStack spacing={4} align="stretch">
              <Heading size="md" color="yellow.600">Leaderboard</Heading>
              
              <VStack spacing={3} align="stretch">
                {leaderboard.map((entry, index) => (
                  <Card key={entry.user_id} 
                        bg={entry.name === 'You' ? 'yellow.50' : 'white'} 
                        border="1px solid" 
                        borderColor={entry.name === 'You' ? 'yellow.200' : 'gray.200'}>
                    <CardBody p={3}>
                      <HStack spacing={3} align="center">
                        <HStack spacing={2}>
                          <Text fontWeight="bold" color={index < 3 ? 'yellow.600' : 'gray.600'}>
                            #{entry.rank}
                          </Text>
                          <Avatar size="sm" name={entry.name}>
                            {entry.avatar}
                          </Avatar>
                        </HStack>
                        
                        <VStack align="start" spacing={1} flex={1}>
                          <Text fontWeight="bold">{entry.name}</Text>
                          <Text fontSize="sm" color="gray.600">
                            {entry.achievements} achievements • {entry.streak} day streak
                          </Text>
                        </VStack>
                        
                        <VStack align="end" spacing={1}>
                          <Text fontWeight="bold" color="yellow.600">{entry.points} pts</Text>
                          {index < 3 && (
                            <Box p={1} bg="yellow.100" borderRadius="full">
                              <FaTrophy size={12} color="#D69E2E" />
                            </Box>
                          )}
                        </VStack>
                      </HStack>
                    </CardBody>
                  </Card>
                ))}
              </VStack>
            </VStack>
          </CardBody>
        </Card>
      </VStack>
    </Box>
  );
};

export default HealthGamification; 