import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Card,
  CardContent,
  CardHeader,
  Typography,
  CircularProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Alert,
  Box,
  Tab,
  Tabs,
} from '@mui/material';
import Grid from '@mui/material/Grid';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import {
  Check as CheckIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  NotificationsActive as NotificationsIcon,
  AccessTime as TimeIcon
} from '@mui/icons-material';
import type { AlertAnalyticsData, AlertRiskLevel, AlertStatus } from '../../types/alert';

// Color schemes for charts
const RISK_LEVEL_COLORS = {
  low: '#4caf50',
  medium: '#ff9800',
  high: '#f44336',
  emergency: '#9c27b0'
};

const STATUS_COLORS = {
  pending: '#9e9e9e',
  sent: '#2196f3',
  delivered: '#8bc34a',
  acknowledged: '#4caf50',
  failed: '#f44336',
  escalated: '#ff9800'
};

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`alert-analytics-tabpanel-${index}`}
      aria-labelledby={`alert-analytics-tab-${index}`}
      {...other}
      style={{ paddingTop: '20px' }}
    >
      {value === index && <Box>{children}</Box>}
    </div>
  );
}

function a11yProps(index: number) {
  return {
    id: `alert-analytics-tab-${index}`,
    'aria-controls': `alert-analytics-tabpanel-${index}`,
  };
}

// Format time duration from seconds
const formatDuration = (seconds: number): string => {
  if (seconds < 60) return `${Math.round(seconds)}s`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${Math.round(seconds % 60)}s`;
  return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`;
};

// Format date to readable string
const formatDate = (dateStr: string): string => {
  const date = new Date(dateStr);
  return date.toLocaleString();
};

// Calculate status from risk level
const getChipColor = (risk: AlertRiskLevel): string => {
  return RISK_LEVEL_COLORS[risk] || '#9e9e9e';
};

const getStatusIcon = (status: AlertStatus) => {
  switch (status) {
    case 'acknowledged':
      return <CheckIcon />;
    case 'delivered':
      return <NotificationsIcon />;
    case 'escalated':
      return <WarningIcon />;
    case 'failed':
      return <ErrorIcon />;
    default:
      return <TimeIcon />;
  }
};

const AlertsAnalytics: React.FC = () => {
  const [analyticsData, setAnalyticsData] = useState<AlertAnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tabValue, setTabValue] = useState(0);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  useEffect(() => {
    const fetchAlertAnalytics = async () => {
      try {
        setLoading(true);
        const response = await axios.get('/api/v1/alert/analytics');
        setAnalyticsData(response.data.data);
        setError(null);
      } catch (err) {
        console.error('Error fetching alert analytics:', err);
        setError('Failed to load alert analytics. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchAlertAnalytics();

    // Refresh data every 5 minutes
    const interval = setInterval(fetchAlertAnalytics, 5 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height="300px">
        <CircularProgress />
        <Typography variant="body1" style={{ marginLeft: '10px' }}>
          Loading alert analytics...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ my: 2 }}>
        {error}
      </Alert>
    );
  }

  if (!analyticsData) {
    return (
      <Alert severity="info" sx={{ my: 2 }}>
        No alert data available.
      </Alert>
    );
  }

  const { statistics, statsByCategory, recentAlerts, deliveryTrends } = analyticsData;

  // Prepare data for status chart
  const statusData = Object.entries(statsByCategory.byStatus).map(([status, count]) => ({
    name: status,
    value: count,
    color: STATUS_COLORS[status as AlertStatus]
  }));

  // Prepare data for risk level chart
  const riskData = Object.entries(statsByCategory.byLevel).map(([level, count]) => ({
    name: level,
    value: count,
    color: RISK_LEVEL_COLORS[level as AlertRiskLevel]
  }));

  return (
    <div>
      <Typography variant="h4" component="h2" gutterBottom>
        Alert System Analytics
      </Typography>

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}>
        <Tabs value={tabValue} onChange={handleTabChange} aria-label="alert analytics tabs">
          <Tab label="Overview" {...a11yProps(0)} />
          <Tab label="Recent Alerts" {...a11yProps(1)} />
          <Tab label="Trends" {...a11yProps(2)} />
        </Tabs>
      </Box>

      <TabPanel value={tabValue} index={0}>
        <Grid container spacing={3}>
          {/* Key Statistics */}
          <Grid item xs={12} md={12}>
            <Card>
              <CardHeader title="Key Metrics" />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={6} sm={3}>
                    <Box textAlign="center" p={1}>
                      <Typography variant="h6">{statistics.total_alerts}</Typography>
                      <Typography variant="body2" color="textSecondary">
                        Total Alerts
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Box textAlign="center" p={1}>
                      <Typography variant="h6">
                        {statistics.delivery_rate !== undefined
                          ? `${(statistics.delivery_rate * 100).toFixed(1)}%`
                          : 'N/A'}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Delivery Rate
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Box textAlign="center" p={1}>
                      <Typography variant="h6">{statistics.ack_count}</Typography>
                      <Typography variant="body2" color="textSecondary">
                        Acknowledged
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Box textAlign="center" p={1}>
                      <Typography variant="h6">
                        {statistics.avg_ack_time_seconds
                          ? formatDuration(statistics.avg_ack_time_seconds)
                          : 'N/A'}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Avg Response Time
                      </Typography>
                    </Box>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>

          {/* Status Distribution */}
          <Grid item xs={12} sm={6}>
            <Card style={{ height: '100%' }}>
              <CardHeader title="Alerts by Status" />
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={statusData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      label={(entry) => entry.name}
                    >
                      {statusData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value, name) => [`${value}`, name]} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Risk Level Distribution */}
          <Grid item xs={12} sm={6}>
            <Card style={{ height: '100%' }}>
              <CardHeader title="Alerts by Risk Level" />
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={riskData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      label={(entry) => entry.name}
                    >
                      {riskData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value, name) => [`${value}`, name]} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </TabPanel>

      <TabPanel value={tabValue} index={1}>
        <Card>
          <CardHeader title="Recent Alerts" />
          <CardContent>
            <TableContainer component={Paper}>
              <Table aria-label="recent alerts table">
                <TableHead>
                  <TableRow>
                    <TableCell>Alert ID</TableCell>
                    <TableCell>Time</TableCell>
                    <TableCell>Risk Level</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Message</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {recentAlerts.length > 0 ? (
                    recentAlerts.map((alert) => (
                      <TableRow key={alert.alert_id}>
                        <TableCell>{alert.alert_id.substring(0, 8)}...</TableCell>
                        <TableCell>{formatDate(alert.timestamp)}</TableCell>
                        <TableCell>
                          <Chip
                            label={alert.risk_level.toUpperCase()}
                            style={{
                              backgroundColor: getChipColor(alert.risk_level),
                              color: 'white'
                            }}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Chip
                            icon={getStatusIcon(alert.status)}
                            label={alert.status}
                            style={{
                              backgroundColor: STATUS_COLORS[alert.status],
                              color: 'white'
                            }}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2" noWrap style={{ maxWidth: 200 }}>
                            {alert.message}
                          </Typography>
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={5} align="center">
                        <Typography variant="body2">No recent alerts</Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      </TabPanel>

      <TabPanel value={tabValue} index={2}>
        <Card>
          <CardHeader title="Delivery & Acknowledgment Trends" />
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart
                data={deliveryTrends}
                margin={{
                  top: 5,
                  right: 30,
                  left: 20,
                  bottom: 5,
                }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="delivered"
                  name="Delivered"
                  stroke={STATUS_COLORS.delivered}
                  activeDot={{ r: 8 }}
                />
                <Line
                  type="monotone"
                  dataKey="acknowledged"
                  name="Acknowledged"
                  stroke={STATUS_COLORS.acknowledged}
                  activeDot={{ r: 8 }}
                />
                <Line
                  type="monotone"
                  dataKey="escalated"
                  name="Escalated"
                  stroke={STATUS_COLORS.escalated}
                  activeDot={{ r: 8 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </TabPanel>
    </div>
  );
};

export default AlertsAnalytics;