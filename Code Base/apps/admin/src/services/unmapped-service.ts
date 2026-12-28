import { API_CONFIG, apiRequest } from "@/services/api-client";
import type {
  HazardRecord,
  MLModelStatus,
  PaymentTransaction,
  ReportItem,
  RouteRecord,
  ServicePlace,
  SystemServiceStatus,
  TouristSpot,
  VerificationCandidate,
} from "@/types";

/**
 * Integration-ready service adapters for the future UNMAPPED FastAPI + PostgreSQL/PostGIS backend.
 * Currently paired with the local Demo Store when NEXT_PUBLIC_BACKEND_API_URL is unset.
 */
export const unmappedService = {
  isConnectedToBackend(): boolean {
    return !API_CONFIG.isDemoMode;
  },

  async fetchSystemHealth(): Promise<{
    demoMode: boolean;
    services: SystemServiceStatus[];
    checkedAt: string;
  }> {
    return apiRequest("/api/health");
  },

  async fetchTouristSpots(): Promise<TouristSpot[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<TouristSpot[]>("/api/v1/admin/spots");
  },

  async fetchVerificationCandidates(): Promise<VerificationCandidate[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<VerificationCandidate[]>("/api/v1/admin/verification/candidates");
  },

  async fetchRoutes(): Promise<RouteRecord[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<RouteRecord[]>("/api/v1/admin/routes");
  },

  async fetchServices(): Promise<ServicePlace[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<ServicePlace[]>("/api/v1/admin/services");
  },

  async fetchHazards(): Promise<HazardRecord[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<HazardRecord[]>("/api/v1/admin/hazards");
  },

  async fetchMLModels(): Promise<MLModelStatus[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<MLModelStatus[]>("/api/v1/admin/ml/models");
  },

  async fetchReports(): Promise<ReportItem[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<ReportItem[]>("/api/v1/admin/reports");
  },

  async fetchPayments(): Promise<PaymentTransaction[] | null> {
    if (API_CONFIG.isDemoMode) return null;
    return apiRequest<PaymentTransaction[]>("/api/v1/admin/payments");
  },
};
