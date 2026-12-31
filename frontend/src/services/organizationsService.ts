import { api } from './api';
import { PaginatedResponse } from '../types';

export interface Organization {
  id: string;
  name: string;
  org_type: string;
  registration_number: string;
  contact_email: string;
  contact_phone: string;
  address: string;
  city: string;
  country: string;
  is_active: boolean;
  member_count: number;
  center_count: number;
  created_at: string;
}

export interface RecyclingCenter {
  id: string;
  organization: string;
  organization_name: string;
  name: string;
  facility_code: string;
  address: string;
  city: string;
  capacity_tonnes_per_day: string;
  accepted_categories: string[];
  operating_hours: string;
  manager_name: string;
  contact_phone: string;
  is_operational: boolean;
}

export interface ScrapDealer {
  id: string;
  organization: string | null;
  organization_name: string | null;
  business_name: string;
  license_number: string;
  contact_person: string;
  email: string;
  phone: string;
  city: string;
  specialized_categories: string[];
  reliability_rating: string;
  is_verified: boolean;
}

export const organizationsService = {
  async listOrganizations(): Promise<Organization[]> {
    const res = await api.get<PaginatedResponse<Organization>>('/orgs/organizations/');
    return res.data.results;
  },
  async createOrganization(payload: Partial<Organization>): Promise<Organization> {
    const res = await api.post<Organization>('/orgs/organizations/', payload);
    return res.data;
  },
  async listCenters(): Promise<RecyclingCenter[]> {
    const res = await api.get<PaginatedResponse<RecyclingCenter>>('/orgs/centers/');
    return res.data.results;
  },
  async createCenter(payload: Partial<RecyclingCenter>): Promise<RecyclingCenter> {
    const res = await api.post<RecyclingCenter>('/orgs/centers/', payload);
    return res.data;
  },
  async listDealers(): Promise<ScrapDealer[]> {
    const res = await api.get<PaginatedResponse<ScrapDealer>>('/orgs/dealers/');
    return res.data.results;
  },
  async createDealer(payload: Partial<ScrapDealer>): Promise<ScrapDealer> {
    const res = await api.post<ScrapDealer>('/orgs/dealers/', payload);
    return res.data;
  },
};
