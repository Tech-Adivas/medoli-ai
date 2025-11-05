import { Link } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>TechAdivas Stationery Wholesale</Text>
      <Text style={styles.subtitle}>
        AI-assisted bulk procurement for retailers, schools, and offices.
      </Text>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Quick Actions</Text>
        <Link href="/quotes" style={styles.link}>
          Generate Smart Quote ➜
        </Link>
        <Link href="/inventory" style={styles.link}>
          Browse Inventory ➜
        </Link>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Coming Soon</Text>
        <Text style={styles.body}>
          Predictive restock schedules, AI negotiation assistant, and analytics dashboards integrate here.
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#F8F9FC'
  },
  heading: {
    fontSize: 26,
    fontWeight: '700',
    color: '#102A43',
    marginBottom: 8
  },
  subtitle: {
    fontSize: 16,
    color: '#627D98',
    marginBottom: 24
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 6 },
    shadowOpacity: 0.08,
    shadowRadius: 12,
    elevation: 3
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 12,
    color: '#243B53'
  },
  link: {
    fontSize: 16,
    color: '#2D6AE3',
    marginBottom: 8
  },
  body: {
    fontSize: 15,
    color: '#486581'
  }
});
