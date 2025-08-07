import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Select, Spinner, Stat, StatLabel, StatNumber, StatHelpText, StatArrow, Badge, useToast, Divider, SimpleGrid, Flex
} from '@chakra-ui/react';
import { FaDna, FaHeartbeat, FaBrain, FaUserMd, FaChartLine, FaCheckCircle, FaExclamationTriangle } from 'react-icons/fa';

interface DigitalTwinStatus {
  twin_id: string;
  patient_id: string;
  status: string;
  creation_time: string;
  last_updated: string;
  patient_profile: {
    age: number;
    gender: string;
    bmi: number;
    diagnoses_count: number;
    medications_count: number;
  };
  current_state: {
    heart_rate: number | null;
    blood_pressure: string | null;
    last_measurement: string | null;
  };
  simulation_history: {
    total_simulations: number;
    recent_simulations: Array<{
      simulation_id: string;
      type: string;
      success_probability: number;
      timestamp: string;
    }>;
  };
  capabilities: {
    systems_modeled: string[];
    prediction_types: string[];
    real_time_updates: boolean;
  };
}

export const DigitalHealthTwin: React.FC<{ onBack?: () => void }> = ({ onBack }) => {
  const [form, setForm] = useState({
    patient_id: '',
    age: '',
    gender: 'female',
    height: '',
    weight: '',
    medical_history: '',
    medications: '',
    allergies: '',
    lifestyle_factors: '',
  });
  const [loading, setLoading] = useState(false);
  const [twinStatus, setTwinStatus] = useState<DigitalTwinStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const toast = useToast();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleCreateTwin = async () => {
    setLoading(true);
    setError(null);
    setTwinStatus(null);
    try {
      const res = await fetch('/api/digital-twin/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          patient_id: form.patient_id,
          age: Number(form.age),
          gender: form.gender,
          height: Number(form.height),
          weight: Number(form.weight),
          medical_history: form.medical_history.split(','),
          medications: form.medications.split(','),
          allergies: form.allergies.split(','),
          lifestyle_factors: form.lifestyle_factors ? JSON.parse(form.lifestyle_factors) : {},
        }),
      });
      if (!res.ok) throw new Error('Failed to create digital twin');
      const data = await res.json();
      setTwinStatus(data);
      toast({ title: 'Digital Twin Created', status: 'success' });
    } catch (err: any) {
      setError(err.message);
      toast({ title: 'Error', description: err.message, status: 'error' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box p={6} maxW="800px" mx="auto">
      <HStack mb={4} justify="space-between">
        <Heading size="lg">Digital Health Twin</Heading>
        {onBack && <Button onClick={onBack} variant="outline">Back</Button>}
      </HStack>
      <Text mb={4} color="gray.600">Create a virtual patient replica for simulation and outcome prediction.</Text>
      <Card mb={6}>
        <CardBody>
          <VStack spacing={4} align="stretch">
            <HStack>
              <Input name="patient_id" placeholder="Patient ID" value={form.patient_id} onChange={handleChange} />
              <Input name="age" placeholder="Age" type="number" value={form.age} onChange={handleChange} />
              <Select name="gender" value={form.gender} onChange={handleChange}>
                <option value="female">Female</option>
                <option value="male">Male</option>
                <option value="other">Other</option>
              </Select>
            </HStack>
            <HStack>
              <Input name="height" placeholder="Height (cm)" type="number" value={form.height} onChange={handleChange} />
              <Input name="weight" placeholder="Weight (kg)" type="number" value={form.weight} onChange={handleChange} />
            </HStack>
            <Input name="medical_history" placeholder="Medical History (comma separated)" value={form.medical_history} onChange={handleChange} />
            <Input name="medications" placeholder="Medications (comma separated)" value={form.medications} onChange={handleChange} />
            <Input name="allergies" placeholder="Allergies (comma separated)" value={form.allergies} onChange={handleChange} />
            <Input name="lifestyle_factors" placeholder='Lifestyle Factors (JSON: {"smoking_status":"never"})' value={form.lifestyle_factors} onChange={handleChange} />
            <Button colorScheme="blue" onClick={handleCreateTwin} isLoading={loading}>Create Digital Twin</Button>
          </VStack>
        </CardBody>
      </Card>
      {error && <Text color="red.500" mb={4}>{error}</Text>}
      {loading && <Spinner size="lg" />}
      {twinStatus && (
        <Box mt={6}>
          <Heading size="md" mb={2}>Twin Status</Heading>
          <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
            <Card>
              <CardBody>
                <Stat>
                  <StatLabel>Status</StatLabel>
                  <StatNumber>{twinStatus.status}</StatNumber>
                  <StatHelpText>Created: {new Date(twinStatus.creation_time).toLocaleString()}</StatHelpText>
                </Stat>
                <Divider my={2} />
                <Text><b>Patient ID:</b> {twinStatus.patient_id}</Text>
                <Text><b>Age:</b> {twinStatus.patient_profile.age}</Text>
                <Text><b>Gender:</b> {twinStatus.patient_profile.gender}</Text>
                <Text><b>BMI:</b> {twinStatus.patient_profile.bmi}</Text>
                <Text><b>Diagnoses:</b> {twinStatus.patient_profile.diagnoses_count}</Text>
                <Text><b>Medications:</b> {twinStatus.patient_profile.medications_count}</Text>
              </CardBody>
            </Card>
            <Card>
              <CardBody>
                <Stat>
                  <StatLabel>Current State</StatLabel>
                  <StatNumber>{twinStatus.current_state.heart_rate ?? '--'} bpm</StatNumber>
                  <StatHelpText>BP: {twinStatus.current_state.blood_pressure ?? '--'}</StatHelpText>
                </Stat>
                <Divider my={2} />
                <Text><b>Last Measurement:</b> {twinStatus.current_state.last_measurement ?? '--'}</Text>
                <Text><b>Systems Modeled:</b> {twinStatus.capabilities.systems_modeled.join(', ')}</Text>
                <Text><b>Prediction Types:</b> {twinStatus.capabilities.prediction_types.join(', ')}</Text>
                <Badge colorScheme={twinStatus.capabilities.real_time_updates ? 'green' : 'gray'} mt={2}>
                  {twinStatus.capabilities.real_time_updates ? 'Real-Time Updates' : 'Static'}
                </Badge>
              </CardBody>
            </Card>
          </SimpleGrid>
          <Box mt={4}>
            <Heading size="sm" mb={2}>Recent Simulations</Heading>
            {twinStatus.simulation_history.recent_simulations.length === 0 ? (
              <Text>No simulations yet.</Text>
            ) : (
              <VStack align="stretch">
                {twinStatus.simulation_history.recent_simulations.map(sim => (
                  <Box key={sim.simulation_id} p={2} borderWidth={1} borderRadius="md">
                    <HStack>
                      <FaChartLine />
                      <Text><b>Type:</b> {sim.type}</Text>
                      <Text><b>Success:</b> {Math.round(sim.success_probability * 100)}%</Text>
                      <Text><b>Time:</b> {new Date(sim.timestamp).toLocaleString()}</Text>
                    </HStack>
                  </Box>
                ))}
              </VStack>
            )}
          </Box>
        </Box>
      )}
    </Box>
  );
};

export default DigitalHealthTwin; 