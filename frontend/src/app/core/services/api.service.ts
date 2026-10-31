import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import {
  Customer,
  CustomerSummary,
  Plan,
  Settings,
  CustomerAnalysis,
  OverviewStats,
  HeatmapCell,
  PriorityOpportunity,
  ProductMatch,
} from '../models/leadmatch.model';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private http = inject(HttpClient);
  private base = environment.apiUrl;

  // Health
  getHealth(): Observable<{ status: string }> {
    return this.http.get<{ status: string }>(`${this.base}/health`);
  }

  // Customers
  getCustomers(): Observable<CustomerSummary[]> {
    return this.http.get<CustomerSummary[]>(`${this.base}/customers`);
  }

  getCustomer(id: string): Observable<Customer> {
    return this.http.get<Customer>(`${this.base}/customers/${id}`);
  }

  // Products
  getProducts(): Observable<Plan[]> {
    return this.http.get<Plan[]>(`${this.base}/products`);
  }

  getProduct(planId: string): Observable<Plan> {
    return this.http.get<Plan>(`${this.base}/products/${planId}`);
  }

  getProductMatches(planId: string): Observable<ProductMatch[]> {
    return this.http.get<ProductMatch[]>(`${this.base}/products/${planId}/matches`);
  }

  // Settings
  getSettings(): Observable<Settings> {
    return this.http.get<Settings>(`${this.base}/settings`);
  }

  updateSettings(settings: Settings): Observable<Settings> {
    return this.http.put<Settings>(`${this.base}/settings`, settings);
  }

  resetSettings(): Observable<Settings> {
    return this.http.post<Settings>(`${this.base}/settings/reset`, {});
  }

  // Analysis
  runAnalysis(modelName: string): Observable<CustomerAnalysis[]> {
    return this.http.post<CustomerAnalysis[]>(`${this.base}/analysis`, { model_name: modelName });
  }

  getAnalysisResults(): Observable<CustomerAnalysis[]> {
    return this.http.get<CustomerAnalysis[]>(`${this.base}/analysis/results`);
  }

  getCustomerAnalysis(customerId: string): Observable<CustomerAnalysis> {
    return this.http.get<CustomerAnalysis>(`${this.base}/analysis/results/${customerId}`);
  }

  // Overview
  getOverviewStats(): Observable<OverviewStats> {
    return this.http.get<OverviewStats>(`${this.base}/overview/stats`);
  }

  getHeatmap(): Observable<HeatmapCell[]> {
    return this.http.get<HeatmapCell[]>(`${this.base}/overview/heatmap`);
  }

  getPriorities(): Observable<PriorityOpportunity[]> {
    return this.http.get<PriorityOpportunity[]>(`${this.base}/overview/priorities`);
  }

  // Models
  getModelMetrics(): Observable<any> {
    return this.http.get<any>(`${this.base}/models/metrics`);
  }

  getFeatureImportance(modelName: string, task: string = 'category'): Observable<Record<string, number>> {
    return this.http.get<Record<string, number>>(`${this.base}/models/feature-importance/${modelName}?task=${task}`);
  }

  // Download URLs
  getDownloadUrl(type: string, id?: string): string {
    if (type === 'customer' && id) {
      return `${this.base}/downloads/customer/${id}`;
    }
    return `${this.base}/downloads/${type}`;
  }
}

