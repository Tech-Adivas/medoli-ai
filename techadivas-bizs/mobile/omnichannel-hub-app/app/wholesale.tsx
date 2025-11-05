import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function WholesaleScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>Wholesale Command Center</Text>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Live Operations</Text>
        <Text style={styles.body}>Orders awaiting confirmation: 5</Text>
        <Text style={styles.body}>AI forecast accuracy: 92%</Text>
        <Text style={styles.body}>Rider utilization: 68%</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Shared Shelf Integrations</Text>
        <Text style={styles.body}>
          Pulls top-performing micro-entrepreneur SKUs and syncs inventory to wholesale pricing tiers.
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#F0FDFA'
  },
  heading: {
    fontSize: 26,
    fontWeight: '700',
    color: '#0F766E',
    marginBottom: 18
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 18,
    padding: 20,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#5EEAD4'
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 10,
    color: '#0F766E'
  },
  body: {
    fontSize: 15,
    color: '#115E59',
    marginBottom: 6
  }
});
