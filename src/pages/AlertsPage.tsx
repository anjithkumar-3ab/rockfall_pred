import React from 'react';
import { Container, Typography, Box, Paper, Divider } from '@mui/material';
import AlertsAnalytics from '../components/charts/AlertsAnalytics';

const AlertsPage: React.FC = () => {
  return (
    <Container maxWidth="xl">
      <Box my={4}>
        <Typography variant="h4" component="h1" gutterBottom>
          Alert System Dashboard
        </Typography>
        <Typography variant="body1" color="textSecondary" paragraph>
          Monitor and analyze alert delivery and response metrics
        </Typography>
        <Divider sx={{ mb: 4 }} />
        
        <Paper elevation={2} sx={{ p: 3 }}>
          <AlertsAnalytics />
        </Paper>
      </Box>
    </Container>
  );
};

export default AlertsPage;