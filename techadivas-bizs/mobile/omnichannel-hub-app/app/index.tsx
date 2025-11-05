import { ScrollView, StyleSheet, Text, View } from 'react-native';

export default function HomeScreen() {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.heading}>TechAdivas Omnichannel Hub</Text>
      <Text style={styles.subtitle}>
        One app orchestrating wholesale and retail experiences across grocery and stationery verticals.
      </Text>

      <View style={styles.panel}>
        <Text style={styles.panelTitle}>Unified Insights</Text>
        <Text style={styles.body}>
          Coming soon: cross-vertical analytics, shared-shelf performance, and AI recommendations for
          merchandising bundles.
        </Text>
      </View>

      <View style={styles.panel}>
        <Text style={styles.panelTitle}>Context Switching</Text>
        <Text style={styles.body}>
          Seamlessly toggle between retail ordering flows and wholesale procurement missions with role-
          aware workspaces.
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 24,
    backgroundColor: '#0F172A'
  },
  heading: {
    fontSize: 28,
    fontWeight: '700',
    color: '#F8FAFC',
    marginBottom: 12
  },
  subtitle: {
    fontSize: 16,
    color: '#CBD5F5',
    marginBottom: 24
  },
  panel: {
    backgroundColor: '#1E293B',
    borderRadius: 20,
    padding: 22,
    marginBottom: 18,
    borderWidth: 1,
    borderColor: '#38BDF8'
  },
  panelTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#E2E8F0',
    marginBottom: 10
  },
  body: {
    fontSize: 15,
    color: '#94A3B8'
  }
});
