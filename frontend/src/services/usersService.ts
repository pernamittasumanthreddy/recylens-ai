import { api } from './api';
import { PaginatedResponse, User } from '../types';

export interface RoleRecord {
  id: string;
  code: string;
  name: string;
  description: string;
  is_system: boolean;
}

export const usersService = {
  async listUsers(params?: { search?: string; role__code?: string; is_active?: string }): Promise<User[]> {
    const res = await api.get<PaginatedResponse<User>>('/auth/users/', { params });
    return res.data.results;
  },
  async listRoles(): Promise<RoleRecord[]> {
    const res = await api.get<RoleRecord[]>('/auth/roles/');
    return res.data;
  },
  async toggleActive(userId: string): Promise<User> {
    const res = await api.post<User>(`/auth/users/${userId}/toggle_active/`);
    return res.data;
  },
  async createUser(payload: {
    email: string;
    full_name: string;
    role: string;
    password?: string;
    job_title?: string;
  }): Promise<User> {
    const res = await api.post<User>('/auth/users/', payload);
    return res.data;
  },
};
