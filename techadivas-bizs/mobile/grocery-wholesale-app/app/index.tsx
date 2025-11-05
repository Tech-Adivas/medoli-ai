import { Link } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>Instant Grocery Wholesale</Text>
      <Text style={styles.subtitle}>
        Manage procurement, AI forecasts, and delivery orchestration for kiranas and HORECA partners.
      </Text>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Today&apos;s Overview</Text>
        <Text style={styles.body}>• 4 pending purchase orders</Text>
        <Text style={styles.body}>• 2 route optimizations suggested</Text>
        <Text style={styles.body}>• Demand spike detected in fresh produce</Text>
        <Link href="/routes" style={styles.link}>
          View Delivery Routes ➜
        </Link>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>AI Toolkit</Text>
        <Text style={styles.body}>
          Coming soon: voice PO creation, supplier scorecards, and carbon footprint dashboards.
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#F1F5F2'
  },
  heading: {
    fontSize: 28,
    fontWeight: '700',
    color: '#081C15',
    marginBottom: 12
  },
  subtitle: {
    fontSize: 16,
    color: '#1B4332',
    marginBottom: 24
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 18,
    padding: 20,
    marginBottom: 18,
    borderWidth: 1,
    borderColor: '#D8F3DC'
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 12,
    color: '#2D6A4F'
  },
  body: {
    fontSize: 15,
    color: '#40916C',
    marginBottom: 6
  },
  link: {
    marginTop: 12,
    fontSize: 16,
    color: '#2D6A4F'
  }
});
