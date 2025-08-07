import React, { useState } from 'react';
import {
  Box, VStack, HStack, Text, Button, Card, CardBody, Heading, Input, Spinner, Stat, StatLabel, StatNumber, StatHelpText, Badge, useToast, Divider, SimpleGrid, Flex
} from '@chakra-ui/react';
import { FaDna, FaFileUpload, FaChartLine, FaCheckCircle, FaExclamationTriangle, FaUserMd, FaPills } from 'react-icons/fa';

interface GenomicsResult {
  patient_id: string;
  variant_analysis: string;
  pharmacogenomics: string;
  recommendations: string[];
  risk_assessment: string;
}

export const GenomicsAIDashboard: React.FC<{ onBack?: () => void }> = ({ onBack }) => {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<GenomicsResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const toast = useToast();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const formData = new FormData();
      formData.append('genome_data', file);
      formData.append('patient_id', 'demo_patient');
      const res = await fetch('/api/genomics/analyze-variants', {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error('Failed to analyze genome');
      const data = await res.json();
      setResult(data);
      toast({ title: 'Genomics Analysis Complete', status: 'success' });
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
        <Heading size="lg">Genomics AI Dashboard</Heading>
        {onBack && <Button onClick={onBack} variant="outline">Back</Button>}
      </HStack>
      <Text mb={4} color="gray.600">Upload genetic data for advanced AI-powered analysis and personalized medicine recommendations.</Text>
      <Card mb={6}>
        <CardBody>
          <VStack spacing={4} align="stretch">
            <HStack>
              <Input type="file" accept=".vcf,.txt,.json" onChange={handleFileChange} />
              <Button leftIcon={<FaFileUpload />} colorScheme="blue" onClick={handleAnalyze} isLoading={loading} disabled={!file}>
                Analyze Genome
              </Button>
            </HStack>
          </VStack>
        </CardBody>
      </Card>
      {error && <Text color="red.500" mb={4}>{error}</Text>}
      {loading && <Spinner size="lg" />}
      {result && (
        <Box mt={6}>
          <Heading size="md" mb={2}>Analysis Results</Heading>
          <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
            <Card>
              <CardBody>
                <Stat>
                  <StatLabel>Variant Analysis</StatLabel>
                  <StatNumber>{result.variant_analysis}</StatNumber>
                  <StatHelpText>Patient ID: {result.patient_id}</StatHelpText>
                </Stat>
                <Divider my={2} />
                <Text><b>Risk Assessment:</b> {result.risk_assessment}</Text>
              </CardBody>
            </Card>
            <Card>
              <CardBody>
                <Stat>
                  <StatLabel>Pharmacogenomics</StatLabel>
                  <StatNumber>{result.pharmacogenomics}</StatNumber>
                  <StatHelpText>Personalized Medicine</StatHelpText>
                </Stat>
                <Divider my={2} />
                <Text><b>Recommendations:</b></Text>
                <VStack align="stretch">
                  {result.recommendations.map((rec, i) => (
                    <Badge key={i} colorScheme="green" p={2} borderRadius="md">{rec}</Badge>
                  ))}
                </VStack>
              </CardBody>
            </Card>
          </SimpleGrid>
        </Box>
      )}
    </Box>
  );
};

export default GenomicsAIDashboard; 