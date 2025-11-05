import { Link } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>Grocery Retail by TechAdivas</Text>
      <Text style={styles.subtitle}>
        Ultra-fast delivery, AI meal planners, and sustainability reports directly on your phone.
      </Text>

      <View style={styles.grid}>
        <View style={styles.tile}>
          <Text style={styles.tileTitle}>Pantry IQ</Text>
          <Text style={styles.tileBody}>Upload fridge photos, get instant restock suggestions.</Text>
        </View>
        <View style={styles.tile}>
          <Text style={styles.tileTitle}>Green Score</Text>
          <Text style={styles.tileBody}>Track carbon impact and packaging returns per order.</Text>
        </View>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>What&apos;s next?</Text>
        <Text style={styles.body}>
          Voice ordering, family profiles, and cross-category bundles that blend groceries with
          stationery needs.
        </Text>
        <Link href="/subscriptions" style={styles.link}>
          Manage Smart Subscriptions ➜
        </Link>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#F9FAFB'
  },
  heading: {
    fontSize: 28,
    fontWeight: '700',
    color: '#111827',
    marginBottom: 10
  },
  subtitle: {
    fontSize: 16,
    color: '#374151',
    marginBottom: 24
  },
  grid: {
    flexDirection: 'row',
    gap: 16,
    marginBottom: 24
  },
  tile: {
    flex: 1,
    borderRadius: 18,
    padding: 18,
    backgroundColor: '#E0F2FE'
  },
  tileTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 8,
    color: '#1E3A8A'
  },
  tileBody: {
    fontSize: 14,
    color: '#1E40AF'
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 20,
    padding: 22,
    shadowColor: '#000',
    shadowOpacity: 0.08,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 6 },
    elevation: 2
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 10,
    color: '#0F172A'
  },
  body: {
    fontSize: 15,
    color: '#334155'
  },
  link: {
    marginTop: 14,
    fontSize: 16,
    color: '#2563EB'
  }
});
