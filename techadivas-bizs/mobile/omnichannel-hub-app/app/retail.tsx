import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function RetailScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>Retail Experience</Text>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Recommended Next Order</Text>
        <Text style={styles.body}>Hybrid pack: Weekly groceries + desk essentials bundle.</Text>
        <Text style={styles.body}>Delivery ETA window: 20–30 mins.</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Engagement</Text>
        <Text style={styles.body}>Loyalty score: 640</Text>
        <Text style={styles.body}>Sustainability badge: Silver (next upgrade in 3 returns)</Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#ECFEFF'
  },
  heading: {
    fontSize: 26,
    fontWeight: '700',
    color: '#0E7490',
    marginBottom: 16
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 18,
    padding: 20,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#67E8F9'
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 10,
    color: '#0E7490'
  },
  body: {
    fontSize: 15,
    color: '#155E75',
    marginBottom: 6
  }
});
