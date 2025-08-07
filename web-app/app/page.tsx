'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Mic, 
  MicOff, 
  Store, 
  Search, 
  Video, 
  User, 
  Camera,
  Smartphone,
  Globe,
  Heart,
  Shield,
  Zap
} from 'lucide-react';
import { useVoice } from '@/hooks/useVoice';
import { useAuth } from '@/hooks/useAuth';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useRouter } from 'next/navigation';

export default function HomePage() {
  const [isListening, setIsListening] = useState(false);
  const [voiceCommand, setVoiceCommand] = useState('');
  const { startListening, stopListening, isSupported } = useVoice();
  const { user, isAuthenticated } = useAuth();
  const router = useRouter();

  const handleVoiceCommand = async (command: string) => {
    const lowerCommand = command.toLowerCase();
    
    if (lowerCommand.includes('sell') || lowerCommand.includes('list')) {
      router.push('/sell');
    } else if (lowerCommand.includes('buy') || lowerCommand.includes('search')) {
      router.push('/search');
    } else if (lowerCommand.includes('profile')) {
      router.push('/profile');
    } else if (lowerCommand.includes('live')) {
      router.push('/live');
    } else {
      alert(`I heard: "${command}". Please try again.`);
    }
  };

  const startVoiceRecognition = async () => {
    if (!isSupported) {
      alert('Voice recognition is not supported in your browser');
      return;
    }

    setIsListening(true);
    try {
      await startListening();
    } catch (error) {
      console.error('Voice recognition error:', error);
      setIsListening(false);
    }
  };

  const stopVoiceRecognition = async () => {
    setIsListening(false);
    try {
      const result = await stopListening();
      if (result) {
        handleVoiceCommand(result);
      }
    } catch (error) {
      console.error('Stop voice recognition error:', error);
    }
  };

  const QuickActionCard = ({ 
    icon: Icon, 
    title, 
    description, 
    onClick, 
    color = 'bg-blue-500' 
  }: any) => (
    <motion.div
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
    >
      <Card 
        className="p-6 cursor-pointer hover:shadow-lg transition-shadow"
        onClick={onClick}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && onClick()}
      >
        <div className="flex items-center space-x-4">
          <div className={`p-3 rounded-full ${color} text-white`}>
            <Icon size={24} />
          </div>
          <div>
            <h3 className="font-semibold text-lg">{title}</h3>
            <p className="text-gray-600 text-sm">{description}</p>
          </div>
        </div>
      </Card>
    </motion.div>
  );

  const FeatureCard = ({ 
    icon: Icon, 
    title, 
    description 
  }: any) => (
    <Card className="p-6 text-center">
      <div className="flex justify-center mb-4">
        <div className="p-3 rounded-full bg-blue-100 text-blue-600">
          <Icon size={32} />
        </div>
      </div>
      <h3 className="font-semibold text-lg mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </Card>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <Store className="h-8 w-8 text-blue-600" />
              <h1 className="text-2xl font-bold text-gray-900">Pasaar</h1>
            </div>
            <div className="flex items-center space-x-4">
              {isAuthenticated ? (
                <Button variant="outline" onClick={() => router.push('/profile')}>
                  <User className="h-4 w-4 mr-2" />
                  Profile
                </Button>
              ) : (
                <Button onClick={() => router.push('/login')}>
                  Get Started
                </Button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-4">
        <div className="max-w-7xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
              Welcome to{' '}
              <span className="text-blue-600">Pasaar</span>
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              The world's first AI-powered, voice-first, hyperlocal marketplace. 
              Buy, sell, and connect instantly with voice commands.
            </p>
          </motion.div>

          {/* Voice Command Button */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="mb-12"
          >
            <Button
              size="lg"
              className={`h-20 w-20 rounded-full ${
                isListening ? 'bg-red-500 hover:bg-red-600' : 'bg-blue-600 hover:bg-blue-700'
              }`}
              onClick={isListening ? stopVoiceRecognition : startVoiceRecognition}
              disabled={!isSupported}
            >
              {isListening ? (
                <MicOff className="h-8 w-8" />
              ) : (
                <Mic className="h-8 w-8" />
              )}
            </Button>
            <p className="mt-4 text-lg font-medium text-gray-700">
              {isListening ? 'Listening...' : 'Tap to Speak'}
            </p>
          </motion.div>

          {/* Quick Actions */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.4 }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16"
          >
            <QuickActionCard
              icon={Camera}
              title="Sell Item"
              description="List your items with voice or photos"
              onClick={() => router.push('/sell')}
              color="bg-green-500"
            />
            <QuickActionCard
              icon={Search}
              title="Buy Items"
              description="Find great deals in your area"
              onClick={() => router.push('/search')}
              color="bg-blue-500"
            />
            <QuickActionCard
              icon={Video}
              title="Go Live"
              description="Start live product demos"
              onClick={() => router.push('/live')}
              color="bg-purple-500"
            />
            <QuickActionCard
              icon={User}
              title="Profile"
              description="Manage your account"
              onClick={() => router.push('/profile')}
              color="bg-orange-500"
            />
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 bg-white">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Why Choose Pasaar?
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Built for everyone, regardless of age, tech skills, or literacy
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <FeatureCard
              icon={Mic}
              title="Voice-First"
              description="Everything can be done with voice commands. No typing required."
            />
            <FeatureCard
              icon={Smartphone}
              title="Universal Access"
              description="Works on any device - smartphones, feature phones, or computers."
            />
            <FeatureCard
              icon={Globe}
              title="Hyperlocal"
              description="Connect with buyers and sellers in your immediate area."
            />
            <FeatureCard
              icon={Heart}
              title="Community-Driven"
              description="Build trust through community verification and ratings."
            />
            <FeatureCard
              icon={Shield}
              title="Safe & Secure"
              description="Advanced KYC, escrow protection, and fraud detection."
            />
            <FeatureCard
              icon={Zap}
              title="AI-Powered"
              description="Smart pricing, auto-listing, and intelligent recommendations."
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 bg-blue-600">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2 className="text-4xl font-bold text-white mb-6">
              Ready to Get Started?
            </h2>
            <p className="text-xl text-blue-100 mb-8">
              Join millions of Indians who are already buying and selling on Pasaar
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                size="lg"
                variant="secondary"
                onClick={() => router.push('/register')}
                className="text-lg px-8 py-4"
              >
                Create Account
              </Button>
              <Button
                size="lg"
                variant="outline"
                onClick={() => router.push('/demo')}
                className="text-lg px-8 py-4 border-white text-white hover:bg-white hover:text-blue-600"
              >
                Watch Demo
              </Button>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-3 mb-4">
                <Store className="h-6 w-6" />
                <span className="text-xl font-bold">Pasaar</span>
              </div>
              <p className="text-gray-400">
                Voice-first marketplace for everyone in India
              </p>
            </div>
            <div>
              <h3 className="font-semibold mb-4">For Buyers</h3>
              <ul className="space-y-2 text-gray-400">
                <li>Browse Products</li>
                <li>Voice Search</li>
                <li>Live Demos</li>
                <li>Safe Payments</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-4">For Sellers</h3>
              <ul className="space-y-2 text-gray-400">
                <li>List Products</li>
                <li>Voice Listing</li>
                <li>Go Live</li>
                <li>Analytics</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-4">Support</h3>
              <ul className="space-y-2 text-gray-400">
                <li>Help Center</li>
                <li>Voice Support</li>
                <li>Community</li>
                <li>Contact Us</li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400">
            <p>&copy; 2024 Pasaar. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
} 