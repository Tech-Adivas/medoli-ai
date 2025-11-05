import { Link } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>Curated Stationery, Delivered Fast</Text>
      <Text style={styles.subtitle}>
        Discover AI-personalized desk setups, subscription refills, and eco-friendly collections from
        local makers.
      </Text>

      <View style={styles.heroCard}>
        <View style={styles.heroGraphic}>
          <Text style={styles.heroGraphicText}>✨</Text>
        </View>
        <View style={styles.heroContent}>
          <Text style={styles.heroTitle}>Smart Desk Refill</Text>
          <Text style={styles.heroCaption}>
            Plug into predictive restock plans tuned to your workspace habits.
          </Text>
          <Link href="/collections" style={styles.cta}>
            Explore Collections ➜
          </Link>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Sneak Peek</Text>
        <Text style={styles.body}>
          Upcoming releases add virtual try-before-you-buy using AR and AI lifestyle concierge for
          gift recommendations.
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#FFFFFF'
  },
  heading: {
    fontSize: 28,
    fontWeight: '700',
    color: '#22223B',
    marginBottom: 12
  },
  subtitle: {
    fontSize: 16,
    color: '#4A4E69',
    marginBottom: 24
  },
  heroCard: {
    borderRadius: 20,
    overflow: 'hidden',
    backgroundColor: '#EDF2FB',
    marginBottom: 24
  },
  heroGraphic: {
    width: '100%',
    height: 160,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#F1FAEE'
  },
  heroGraphicText: {
    fontSize: 54
  },
  heroContent: {
    padding: 20
  },
  heroTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#1D3557'
  },
  heroCaption: {
    fontSize: 15,
    color: '#457B9D',
    marginVertical: 10
  },
  cta: {
    fontSize: 16,
    color: '#E63946'
  },
  section: {
    backgroundColor: '#F8F9FA',
    borderRadius: 16,
    padding: 20
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 8,
    color: '#1D3557'
  },
  body: {
    fontSize: 15,
    color: '#495057'
  }
});
