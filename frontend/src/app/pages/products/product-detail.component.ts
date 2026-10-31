import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { Plan, ProductMatch } from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-product-detail',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="breadcrumb">
      <a routerLink="/products">&larr; Back to Catalogue</a>
    </div>

    <div *ngIf="plan" class="product-container">
      <!-- Product Header -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="prod-header">
          <div>
            <div class="badge-row">
              <span class="category-pill">{{ plan.category | uppercase }}</span>
              <span class="font-mono sub-id">{{ plan.plan_id }}</span>
            </div>
            <h1 class="plan-title">{{ plan.plan_name }}</h1>
            <p class="plan-description">{{ plan.description }}</p>
          </div>

          <div class="premium-box font-mono">
            <span class="prem-label">Illustrative Annual Premium</span>
            <span class="prem-value text-green">₹{{ plan.illustrative_annual_premium.toLocaleString() }}</span>
            <span class="cover-spec">Cover: {{ plan.sum_insured > 0 ? '₹' + plan.sum_insured.toLocaleString() : 'Third-Party' }}</span>
          </div>
        </div>

        <div class="spec-grid font-mono">
          <div class="spec-item">
            <span class="spec-name">Product Type</span>
            <span class="spec-data">{{ plan.product_type }}</span>
          </div>
          <div class="spec-item">
            <span class="spec-name">Eligible Age</span>
            <span class="spec-data">{{ plan.minimum_age }} - {{ plan.maximum_age }} years</span>
          </div>
          <div class="spec-item">
            <span class="spec-name">Required Asset</span>
            <span class="spec-data">{{ plan.required_asset ? (plan.required_asset | uppercase) : 'None' }}</span>
          </div>
          <div class="spec-item">
            <span class="spec-name">Company Priority</span>
            <span class="spec-data">{{ (plan.company_priority * 100).toFixed(0) }}%</span>
          </div>
        </div>
      </div>

      <!-- Ranked Prospect Matches -->
      <div class="table-card">
        <div class="table-header">
          <div>
            <h2 class="section-title">Prioritised Customer Leads for {{ plan.plan_name }}</h2>
            <p class="section-subtitle">Ranked by composite suitability (ICP fit, propensity & strategic priority)</p>
          </div>
          <span class="row-count font-mono">{{ matches.length }} Scored Prospects</span>
        </div>

        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th style="width: 180px;">Customer</th>
                <th style="width: 120px;">City</th>
                <th style="width: 120px;">Eligibility</th>
                <th style="width: 90px;">ICP Fit</th>
                <th style="width: 100px;">Propensity</th>
                <th style="width: 100px;">Final Score</th>
                <th style="width: 130px;">Route</th>
                <th>Targeted Matching Rationale</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let m of matches">
                <td>
                  <a [routerLink]="['/customers', m.customer_id]" class="cust-link">
                    <strong>{{ m.customer_name }}</strong>
                  </a>
                  <div class="font-mono sub-id">{{ m.customer_id }}</div>
                </td>
                <td>{{ m.city || 'Unknown' }}</td>
                <td>
                  <span
                    class="badge"
                    [ngClass]="{
                      'badge-green': m.eligibility === 'eligible',
                      'badge-yellow': m.eligibility === 'needs_information',
                      'badge-red': m.eligibility === 'ineligible'
                    }"
                  >
                    {{ m.eligibility }}
                  </span>
                </td>
                <td class="font-mono">{{ (m.icp_score * 100).toFixed(0) }}%</td>
                <td class="font-mono">
                  {{ m.propensity_score !== null ? (m.propensity_score * 100).toFixed(1) + '%' : 'N/A' }}
                </td>
                <td class="font-mono text-green">
                  <strong>{{ (m.final_rank_score * 100).toFixed(1) }}</strong>
                </td>
                <td>
                  <span class="route-pill font-mono">{{ m.recommended_channel }}</span>
                </td>
                <td class="rationale-cell">
                  {{ m.explanation }}
                </td>
              </tr>

              <tr *ngIf="matches.length === 0">
                <td colspan="8" style="text-align: center; padding: 32px; color: var(--text-secondary);">
                  Loading prospect matches...
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .breadcrumb {
      margin-bottom: 16px;
      font-size: 13px;
    }
    .prod-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
      margin-bottom: 20px;
    }
    .badge-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
    }
    .plan-title {
      font-size: 22px;
      font-weight: 600;
    }
    .plan-description {
      color: var(--text-secondary);
      font-size: 13px;
      margin-top: 4px;
      max-width: 700px;
    }
    .premium-box {
      background-color: var(--bg-canvas);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      padding: 14px 18px;
      text-align: right;
      min-width: 220px;
    }
    .prem-label {
      font-size: 10px;
      color: var(--text-secondary);
      text-transform: uppercase;
      display: block;
    }
    .prem-value {
      font-size: 24px;
      font-weight: 700;
      display: block;
      margin: 2px 0;
    }
    .cover-spec {
      font-size: 11px;
      color: var(--text-secondary);
    }
    .spec-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-sm);
      padding: 12px 16px;
      font-size: 12px;
    }
    .spec-item {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .spec-name {
      color: var(--text-secondary);
      font-size: 11px;
    }
    .spec-data {
      font-weight: 600;
      color: var(--text-primary);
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
    .section-subtitle {
      font-size: 12px;
      color: var(--text-secondary);
      margin-top: 2px;
    }
    .row-count {
      font-size: 12px;
      color: var(--text-secondary);
    }
    .font-mono { font-family: var(--font-mono); }
    .sub-id {
      font-size: 11px;
      color: var(--text-secondary);
    }
    .cust-link {
      color: var(--accent-blue);
      text-decoration: none;
    }
    .cust-link:hover {
      text-decoration: underline;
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
  `],
})
export class ProductDetailComponent implements OnInit {
  private api = inject(ApiService);
  private route = inject(ActivatedRoute);

  plan: Plan | null = null;
  matches: ProductMatch[] = [];

  ngOnInit(): void {
    const planId = this.route.snapshot.paramMap.get('planId') || 'HEALTH_10L';
    this.api.getProduct(planId).subscribe((p) => (this.plan = p));
    this.api.getProductMatches(planId).subscribe((m) => (this.matches = m));
  }
}

