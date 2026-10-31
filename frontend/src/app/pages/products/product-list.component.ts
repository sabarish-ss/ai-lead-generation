import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { Plan } from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-product-list',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="page-header">
      <div>
        <h1 class="page-title">Insurance Product Catalogue</h1>
        <p class="page-subtitle">15 illustrative insurance plans across 5 strategic categories</p>
      </div>

      <a [href]="api.getDownloadUrl('products')" class="btn-secondary" download>
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
          <polyline points="7 10 12 15 17 10"></polyline>
          <line x1="12" y1="15" x2="12" y2="3"></line>
        </svg>
        Download Catalogue JSON
      </a>
    </div>

    <!-- Category Groupings -->
    <div *ngFor="let cat of categories" class="category-section">
      <div class="category-header">
        <h2 class="cat-title">{{ cat | uppercase }} INSURANCE</h2>
        <span class="cat-count">3 Plans</span>
      </div>

      <div class="plan-grid">
        <div *ngFor="let plan of getPlansByCategory(cat)" class="plan-card">
          <div class="plan-card-header">
            <span class="plan-badge font-mono">{{ plan.plan_id }}</span>
            <span class="priority-badge">Strategic Priority: {{ (plan.company_priority * 100).toFixed(0) }}%</span>
          </div>

          <h3 class="plan-name">{{ plan.plan_name }}</h3>
          <p class="plan-desc">{{ plan.description }}</p>

          <div class="plan-specs font-mono">
            <div class="spec-row">
              <span class="spec-label">Cover:</span>
              <span class="spec-val">
                {{ plan.sum_insured > 0 ? '₹' + plan.sum_insured.toLocaleString() : 'Statutory TP Cover' }}
              </span>
            </div>
            <div class="spec-row">
              <span class="spec-label">Premium:</span>
              <span class="spec-val text-green">₹{{ plan.illustrative_annual_premium.toLocaleString() }}/yr</span>
            </div>
            <div class="spec-row">
              <span class="spec-label">Age Range:</span>
              <span class="spec-val">{{ plan.minimum_age }} - {{ plan.maximum_age }} yrs</span>
            </div>
            <div class="spec-row" *ngIf="plan.required_asset">
              <span class="spec-label">Asset:</span>
              <span class="spec-val badge badge-yellow">{{ plan.required_asset | uppercase }} required</span>
            </div>
          </div>

          <div class="plan-footer">
            <a [routerLink]="['/products', plan.plan_id]" class="match-btn">
              Find Matching Prospects &rarr;
            </a>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
    }
    .page-title {
      font-size: 22px;
      font-weight: 600;
    }
    .page-subtitle {
      color: var(--text-secondary);
      font-size: 13px;
      margin-top: 4px;
    }
    .category-section {
      margin-bottom: 32px;
    }
    .category-header {
      display: flex;
      align-items: center;
      gap: 12px;
      border-bottom: 1px solid var(--border-default);
      padding-bottom: 8px;
      margin-bottom: 16px;
    }
    .cat-title {
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 0.5px;
    }
    .cat-count {
      font-size: 11px;
      color: var(--text-secondary);
      font-family: var(--font-mono);
      background-color: var(--bg-overlay);
      padding: 1px 6px;
      border-radius: 10px;
    }
    .plan-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 16px;
    }
    .plan-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      padding: 18px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .plan-card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
    }
    .plan-badge {
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 11px;
      color: var(--text-secondary);
    }
    .priority-badge {
      font-size: 11px;
      color: var(--text-secondary);
    }
    .plan-name {
      font-size: 15px;
      font-weight: 600;
      margin-bottom: 6px;
    }
    .plan-desc {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.4;
      margin-bottom: 14px;
    }
    .plan-specs {
      background-color: var(--bg-canvas);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-sm);
      padding: 10px 12px;
      font-size: 12px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-bottom: 16px;
    }
    .spec-row {
      display: flex;
      justify-content: space-between;
    }
    .spec-label {
      color: var(--text-secondary);
    }
    .plan-footer {
      border-top: 1px solid var(--border-muted);
      padding-top: 12px;
    }
    .match-btn {
      color: var(--brand-green);
      font-weight: 600;
      font-size: 13px;
      text-decoration: none;
    }
    .match-btn:hover {
      text-decoration: underline;
    }
    .font-mono { font-family: var(--font-mono); }
  `],
})
export class ProductListComponent implements OnInit {
  api = inject(ApiService);
  products: Plan[] = [];
  categories = ['health', 'term_life', 'car', 'bike', 'home'];

  ngOnInit(): void {
    this.api.getProducts().subscribe((res) => (this.products = res));
  }

  getPlansByCategory(cat: string): Plan[] {
    return this.products.filter((p) => p.category === cat);
  }
}

