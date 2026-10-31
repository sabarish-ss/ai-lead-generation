import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import {
  OverviewStats,
  PriorityOpportunity,
  HeatmapCell,
} from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-overview',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="page-header">
      <div>
        <h1 class="page-title">Sales Intelligence Overview</h1>
        <p class="page-subtitle">Real-time prospect qualification, ICP suitability, and propensity ranking</p>
      </div>

      <div class="action-bar">
        <select [(ngModel)]="selectedModel" class="select-field">
          <option value="random_forest">Random Forest Classifier</option>
          <option value="logistic_regression">Logistic Regression</option>
          <option value="decision_tree">Decision Tree (CART)</option>
          <option value="heuristic">Heuristic Baseline (No ML)</option>
        </select>

        <button (click)="triggerAnalysis()" class="btn-primary" [disabled]="loading">
          <svg *ngIf="!loading" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="23 4 23 10 17 10"></polyline>
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
          </svg>
          <span *ngIf="loading">Scoring...</span>
          <span *ngIf="!loading">Re-Score All Leads</span>
        </button>
      </div>
    </div>

    <!-- KPI Metric Cards -->
    <div class="kpi-grid">
      <div class="kpi-card">
        <span class="kpi-label">Active Prospects</span>
        <span class="kpi-value">{{ stats?.customer_count ?? 10 }}</span>
        <span class="kpi-hint">Seeded enrichment profiles</span>
      </div>

      <div class="kpi-card">
        <span class="kpi-label">High-Suitability Leads</span>
        <span class="kpi-value text-green">{{ stats?.high_fit_count ?? 0 }}</span>
        <span class="kpi-hint">ICP Fit ≥ 70%</span>
      </div>

      <div class="kpi-card">
        <span class="kpi-label">Needs Information</span>
        <span class="kpi-value text-yellow">{{ stats?.needs_info_count ?? 0 }}</span>
        <span class="kpi-hint">Missing asset or budget disclosures</span>
      </div>

      <div class="kpi-card">
        <span class="kpi-label">Contact Suppressed</span>
        <span class="kpi-value text-red">{{ stats?.no_channel_count ?? 0 }}</span>
        <span class="kpi-hint">Opted-out or no valid channel</span>
      </div>
    </div>

    <!-- Filter Toolbar -->
    <div class="toolbar">
      <div class="filter-group">
        <span class="filter-label">CATEGORY:</span>
        <button
          type="button"
          (click)="categoryFilter = 'ALL'"
          class="pill-btn"
          [class.active]="categoryFilter === 'ALL'"
        >
          All ({{ priorities.length }})
        </button>
        <button
          *ngFor="let cat of availableCategories"
          type="button"
          (click)="categoryFilter = cat"
          class="pill-btn"
          [class.active]="categoryFilter === cat"
        >
          {{ cat }}
        </button>
      </div>

      <div class="filter-group">
        <span class="filter-label">ELIGIBILITY:</span>
        <button
          type="button"
          (click)="eligibilityFilter = 'ALL'"
          class="pill-btn"
          [class.active]="eligibilityFilter === 'ALL'"
        >
          All
        </button>
        <button
          type="button"
          (click)="eligibilityFilter = 'eligible'"
          class="pill-btn"
          [class.active]="eligibilityFilter === 'eligible'"
        >
          Eligible Only
        </button>
        <button
          type="button"
          (click)="eligibilityFilter = 'needs_information'"
          class="pill-btn"
          [class.active]="eligibilityFilter === 'needs_information'"
        >
          Needs Info
        </button>
      </div>
    </div>

    <!-- Prioritised Opportunities Table -->
    <div class="table-card">
      <div class="table-header">
        <h2 class="section-title">Prioritised Opportunity Pipeline</h2>
        <span class="row-count">Showing {{ filteredPriorities.length }} scored recommendations</span>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th style="width: 160px;">Prospect</th>
              <th style="width: 100px;">Category</th>
              <th style="width: 180px;">Recommended Plan</th>
              <th style="width: 120px;">Eligibility</th>
              <th style="width: 90px;">ICP Fit</th>
              <th style="width: 110px;">Propensity</th>
              <th style="width: 100px;">Final Rank</th>
              <th style="width: 130px;">Route</th>
              <th>Primary Recommendation Rationale</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let item of filteredPriorities">
              <td>
                <a [routerLink]="['/customers', item.customer_id]" class="cust-link">
                  <strong>{{ item.customer_name }}</strong>
                </a>
                <div class="sub-id font-mono">{{ item.customer_id }}</div>
              </td>
              <td>
                <span class="category-pill">{{ item.category }}</span>
              </td>
              <td>
                <a [routerLink]="['/products', item.plan_id]" class="plan-link">
                  {{ item.plan_name }}
                </a>
              </td>
              <td>
                <span
                  class="badge"
                  [ngClass]="{
                    'badge-green': item.eligibility === 'eligible',
                    'badge-yellow': item.eligibility === 'needs_information',
                    'badge-red': item.eligibility === 'ineligible'
                  }"
                >
                  {{ item.eligibility }}
                </span>
              </td>
              <td class="font-mono">{{ (item.icp_score * 100).toFixed(0) }}%</td>
              <td class="font-mono">
                <span *ngIf="item.propensity_score !== null">{{ (item.propensity_score * 100).toFixed(1) }}%</span>
                <span *ngIf="item.propensity_score === null" class="text-secondary">N/A</span>
              </td>
              <td>
                <strong class="font-mono text-green">{{ (item.final_rank_score * 100).toFixed(1) }}</strong>
              </td>
              <td>
                <span class="route-pill font-mono">{{ item.contact_route }}</span>
              </td>
              <td class="rationale-cell">
                {{ item.main_reason }}
              </td>
            </tr>

            <tr *ngIf="filteredPriorities.length === 0">
              <td colspan="9" style="text-align: center; padding: 32px; color: var(--text-secondary);">
                No opportunities match the selected filters.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Customer x Category Heatmap Matrix -->
    <div class="table-card" style="margin-top: 24px;">
      <div class="table-header">
        <h2 class="section-title">Customer Suitability Matrix (Heatmap)</h2>
        <span class="row-count">Cross-category ICP scores</span>
      </div>

      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Customer</th>
              <th *ngFor="let cat of availableCategories" style="text-align: center;">{{ cat }}</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let cust of distinctCustomers">
              <td>
                <strong>{{ cust.name }}</strong>
                <span class="sub-id font-mono"> ({{ cust.id }})</span>
              </td>
              <td *ngFor="let cat of availableCategories" style="text-align: center;">
                <div class="heatmap-cell" [style.backgroundColor]="getHeatmapColor(cust.id, cat)">
                  {{ getHeatmapLabel(cust.id, cat) }}
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  `,
  styles: [`
    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 24px;
      gap: 16px;
    }
    .page-title {
      font-size: 22px;
      font-weight: 600;
      color: var(--text-primary);
    }
    .page-subtitle {
      color: var(--text-secondary);
      font-size: 13px;
      margin-top: 4px;
    }
    .action-bar {
      display: flex;
      gap: 10px;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .kpi-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
    }
    .kpi-label {
      color: var(--text-secondary);
      font-size: 12px;
      text-transform: uppercase;
      font-weight: 600;
      letter-spacing: 0.5px;
    }
    .kpi-value {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 6px 0;
      font-family: var(--font-mono);
    }
    .kpi-hint {
      color: var(--text-secondary);
      font-size: 11px;
    }
    .text-green { color: var(--brand-green); }
    .text-yellow { color: var(--accent-orange); }
    .text-red { color: var(--accent-red); }

    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: center;
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      padding: 10px 16px;
      margin-bottom: 16px;
    }
    .filter-group {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .filter-label {
      font-size: 11px;
      font-weight: 700;
      color: var(--text-secondary);
      font-family: var(--font-mono);
      margin-right: 4px;
    }
    .pill-btn {
      background-color: var(--bg-canvas);
      color: var(--text-secondary);
      border: 1px solid var(--border-default);
      border-radius: 14px;
      padding: 3px 10px;
      font-size: 12px;
      transition: all 0.15s ease;
    }
    .pill-btn:hover {
      color: var(--text-primary);
      border-color: var(--text-secondary);
    }
    .pill-btn.active {
      background-color: var(--bg-overlay);
      color: #ffffff;
      border-color: var(--brand-green);
      font-weight: 600;
    }
    .table-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      overflow: hidden;
    }
    .table-header {
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border-default);
    }
    .section-title {
      font-size: 14px;
      font-weight: 600;
    }
    .row-count {
      font-size: 12px;
      color: var(--text-secondary);
    }
    .font-mono { font-family: var(--font-mono); }
    .cust-link, .plan-link {
      color: var(--accent-blue);
      text-decoration: none;
    }
    .cust-link:hover, .plan-link:hover {
      text-decoration: underline;
    }
    .sub-id {
      font-size: 11px;
      color: var(--text-secondary);
    }
    .category-pill {
      display: inline-block;
      font-size: 11px;
      font-family: var(--font-mono);
      background-color: var(--bg-overlay);
      padding: 2px 6px;
      border-radius: 4px;
      color: var(--text-secondary);
    }
    .route-pill {
      font-size: 11px;
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      padding: 2px 6px;
      border-radius: 4px;
      color: var(--text-primary);
    }
    .rationale-cell {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.4;
    }
    .heatmap-cell {
      display: inline-block;
      padding: 4px 8px;
      border-radius: 4px;
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 600;
      min-width: 65px;
    }
  `],
})
export class OverviewComponent implements OnInit {
  private api = inject(ApiService);

  stats: OverviewStats | null = null;
  priorities: PriorityOpportunity[] = [];
  heatmap: HeatmapCell[] = [];

  selectedModel = 'random_forest';
  loading = false;

  availableCategories = ['health', 'term_life', 'car', 'bike', 'home'];
  categoryFilter = 'ALL';
  eligibilityFilter = 'ALL';

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.api.getOverviewStats().subscribe((s) => (this.stats = s));
    this.api.getPriorities().subscribe((p) => (this.priorities = p));
    this.api.getHeatmap().subscribe((h) => (this.heatmap = h));
  }

  triggerAnalysis(): void {
    this.loading = true;
    this.api.runAnalysis(this.selectedModel).subscribe({
      next: () => {
        this.loadData();
        this.loading = false;
      },
      error: () => {
        this.loading = false;
      },
    });
  }

  get filteredPriorities(): PriorityOpportunity[] {
    return this.priorities.filter((item) => {
      const matchCat = this.categoryFilter === 'ALL' || item.category === this.categoryFilter;
      const matchElig = this.eligibilityFilter === 'ALL' || item.eligibility === this.eligibilityFilter;
      return matchCat && matchElig;
    });
  }

  get distinctCustomers(): { id: string; name: string }[] {
    const map = new Map<string, string>();
    for (const h of this.heatmap) {
      if (!map.has(h.customer_id)) {
        map.set(h.customer_id, h.customer_name);
      }
    }
    return Array.from(map.entries()).map(([id, name]) => ({ id, name }));
  }

  getHeatmapLabel(customerId: string, category: string): string {
    const cell = this.heatmap.find((h) => h.customer_id === customerId && h.category === category);
    if (!cell) return '-';
    if (cell.eligibility === 'ineligible') return 'Ineligible';
    if (cell.eligibility === 'needs_information') return 'Missing Info';
    return `${(cell.icp_score * 100).toFixed(0)}%`;
  }

  getHeatmapColor(customerId: string, category: string): string {
    const cell = this.heatmap.find((h) => h.customer_id === customerId && h.category === category);
    if (!cell) return 'transparent';
    if (cell.eligibility === 'ineligible') return 'rgba(248, 81, 73, 0.15)';
    if (cell.eligibility === 'needs_information') return 'rgba(210, 153, 34, 0.15)';
    if (cell.icp_score >= 0.7) return 'rgba(45, 186, 78, 0.35)';
    if (cell.icp_score >= 0.4) return 'rgba(45, 186, 78, 0.15)';
    return 'rgba(255, 255, 255, 0.05)';
  }
}

