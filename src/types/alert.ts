// Types for the alert system

// Alert risk levels
export type AlertRiskLevel = 'low' | 'medium' | 'high' | 'emergency';

// Alert statuses
export type AlertStatus = 'pending' | 'sent' | 'delivered' | 'acknowledged' | 'failed' | 'escalated';

// Alert acknowledgment data
export interface AlertAcknowledgment {
  contactPhone: string;
  timestamp: string;
  message?: string;
}

// Alert delivery attempt
export interface AlertDeliveryAttempt {
  contact: string;
  phone: string;
  results: {
    sms?: { status: string; message_id?: string; error?: string };
    whatsapp?: { status: string; message_id?: string; error?: string };
    voice?: { status: string; call_id?: string; error?: string };
  };
}

// Alert details
export interface AlertDetail {
  alert_id: string;
  risk_level: AlertRiskLevel;
  location: { lat: number; lon: number };
  message: string;
  formatted_message: string;
  sensor_data?: Record<string, any>;
  dashboard_url?: string;
  timestamp: string;
  status: AlertStatus;
  acknowledged_at?: string;
  acknowledged_by?: string;
  delivery_attempts?: AlertDeliveryAttempt[];
  escalation_count?: number;
  escalation_time?: string;
}

// Contact information
export interface AlertContact {
  name: string;
  phone: string;
  email?: string;
  geofence?: Array<{
    name: string;
    points: Array<{ lat: number; lon: number }>;
  }>;
}

// Alert statistics
export interface AlertStatistics {
  total_alerts: number;
  escalation_count: number;
  ack_count: number;
  avg_ack_time_seconds: number;
  delivery_rate?: number;
}

// Alert statistics by category
export interface AlertStatsByCategory {
  byLevel: Record<AlertRiskLevel, number>;
  byStatus: Record<AlertStatus, number>;
}

// Full alert analytics data
export interface AlertAnalyticsData {
  statistics: AlertStatistics;
  statsByCategory: AlertStatsByCategory;
  recentAlerts: AlertDetail[];
  deliveryTrends: {
    date: string;
    delivered: number;
    acknowledged: number;
    escalated: number;
  }[];
}

// Alert API response
export interface AlertApiResponse {
  success: boolean;
  alert_id?: string;
  message: string;
  contacts?: string[];
  risk_level?: AlertRiskLevel;
  results?: AlertDeliveryAttempt[];
}