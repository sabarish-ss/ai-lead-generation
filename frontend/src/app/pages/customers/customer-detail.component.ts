import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { Customer, CustomerAnalysis, PlanResult } from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-customer-detail',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="breadcrumb">
      <a routerLink="/customers">&larr; Back to Customers</a>
    </div>

    <div *ngIf="customer" class="detail-container">
      <!-- Header Banner -->
      <div class="header-card">
        <div class="header-main">
          <div class="avatar font-mono">{{ customer.customer_id }}</div>
          <div>
            <h1 class="customer-name">{{ customer.name }}</h1>
            <div class="meta-row">
              <span>{{ customer.personal.city || 'Unknown City' }}</span> &bull;
              <span>{{ customer.personal.occupation || 'Occupation Unspecified' }}</span> &bull;
              <span>{{ customer.personal.employment_type || 'Unspecified' }}</span> &bull;
              <span class="font-mono">{{ customer.email }}</span>
            </div>
          </div>
        </div>

        <div class="header-actions">
          <a [href]="api.getDownloadUrl('customer', customer.customer_id)" class="btn-secondary" download>
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="7 10 12 15 17 10"></polyline>
              <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            Download Analysis JSON
          </a>
        </div>
      </div>

      <!-- Human Handoff / Opt-Out Alerts -->
      <div *ngIf="customer.contact.opted_out" class="alert-banner alert-danger">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"></line>
        </svg>
        <div>
          <strong>Outreach Suppressed:</strong> Customer has explicitly opted out of marketing communications.
        </div>
      </div>

      <div *ngIf="analysis?.human_handoff?.['human_handoff']" class="alert-banner alert-warning">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
          <line x1="12" y1="9" x2="12" y2="13"></line>
          <line x1="12" y1="17" x2="12.01" y2="17"></line>
        </svg>
        <div>
          <strong>Human Handoff Required:</strong> {{ analysis?.human_handoff?.['handoff_reason'] }}
        </div>
      </div>

      <!-- Profile Grid & Contact Card -->
      <div class="grid-2col">
        <!-- Demographics & Assets -->
        <div class="card">
          <h2 class="card-title">Profile Disclosures & Assets</h2>
          <div class="info-list">
            <div class="info-item">
              <span class="info-label">Annual Income Band</span>
              <span class="info-val font-mono">{{ customer.declared_financial.annual_income_band || 'Not disclosed' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Annual Insurance Budget</span>
              <span class="info-val font-mono">
                {{ customer.declared_financial.annual_insurance_budget ? '₹' + customer.declared_financial.annual_insurance_budget.toLocaleString() : 'Not disclosed' }}
              </span>
            </div>
            <div class="info-item">
              <span class="info-label">Household Dependants</span>
              <span class="info-val">
                {{ customer.household.dependants_count !== null ? customer.household.dependants_count : 'Unknown' }}
                <span *ngIf="customer.household.family_cover_requested" class="badge badge-blue">Family Floater Wanted</span>
              </span>
            </div>
            <div class="info-item">
              <span class="info-label">Vehicle & Home Assets</span>
              <span class="info-val">
                <span class="badge" [ngClass]="customer.assets.owns_car ? 'badge-green' : (customer.assets.owns_car === false ? 'badge-red' : 'badge-yellow')">
                  Car: {{ customer.assets.owns_car === true ? 'Yes' : (customer.assets.owns_car === false ? 'No' : 'Unknown') }}
                </span>
                <span class="badge" [ngClass]="customer.assets.owns_bike ? 'badge-green' : (customer.assets.owns_bike === false ? 'badge-red' : 'badge-yellow')" style="margin-left: 4px;">
                  Bike: {{ customer.assets.owns_bike === true ? 'Yes' : (customer.assets.owns_bike === false ? 'No' : 'Unknown') }}
                </span>
                <span class="badge" [ngClass]="customer.assets.owns_home ? 'badge-green' : (customer.assets.owns_home === false ? 'badge-red' : 'badge-yellow')" style="margin-left: 4px;">
                  Home: {{ customer.assets.owns_home === true ? 'Yes' : (customer.assets.owns_home === false ? 'No' : 'Unknown') }}
                </span>
              </span>
            </div>
            <div class="info-item" *ngIf="customer.missing_fields.length > 0">
              <span class="info-label text-yellow">Missing Qualification Data</span>
              <span class="info-val font-mono text-yellow">{{ customer.missing_fields.join(', ') }}</span>
            </div>
          </div>
        </div>

        <!-- Contact Recommendation Card -->
        <div class="card">
          <h2 class="card-title">Permitted Outreach Route</h2>
          <div class="info-list">
            <div class="info-item">
              <span class="info-label">Recommended Channel</span>
              <span class="info-val">
                <span *ngIf="analysis?.contact_recommendation?.recommended_channel" class="badge badge-green" style="font-size: 13px;">
                  {{ analysis?.contact_recommendation?.recommended_channel | uppercase }}
                </span>
                <span *ngIf="!analysis?.contact_recommendation?.recommended_channel" class="badge badge-red">
                  SUPPRESSED
                </span>
              </span>
            </div>
            <div class="info-item">
              <span class="info-label">Routing Rationale</span>
              <span class="info-val">{{ analysis?.contact_recommendation?.channel_reason }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Channel Permissions</span>
              <span class="info-val">
                Email: {{ customer.contact.email_allowed ? '✓' : '✗' }} &bull;
                WhatsApp: {{ customer.contact.whatsapp_allowed ? '✓' : '✗' }} &bull;
                Phone: {{ customer.contact.phone_allowed ? '✓' : '✗' }}
              </span>
            </div>
            <div class="info-item">
              <span class="info-label">Existing Policies</span>
              <span class="info-val">
                <span *ngIf="customer.insurance_history.existing_policies.length === 0">None (New customer)</span>
                <span *ngFor="let p of customer.insurance_history.existing_policies" class="tag">
                  {{ p.category }} ({{ p.plan_id }}) - Renewal in {{ p.renewal_due_days }}d
                </span>
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Top 3 Actionable Recommendations -->
      <div class="section-container">
        <h2 class="section-heading">Top Actionable Product Recommendations</h2>

        <div class="rec-grid">
          <div *ngFor="let rec of analysis?.top_recommendations; let idx = index" class="rec-card">
            <div class="rec-header">
              <span class="rank-badge">#{{ idx + 1 }}</span>
              <div>
                <h3 class="rec-title">{{ rec.plan_name }}</h3>
                <span class="category-pill">{{ rec.category }}</span>
              </div>
              <div class="rec-score">
                <span class="score-num font-mono">{{ (rec.final_rank_score * 100).toFixed(0) }}</span>
                <span class="score-label">Rank Score</span>
              </div>
            </div>

            <p class="rec-explanation">{{ rec.explanation }}</p>

            <div class="rec-footer">
              <span class="badge badge-green">ICP Fit: {{ (rec.icp_score * 100).toFixed(0) }}%</span>
              <span *ngIf="rec.plan_propensity !== null" class="badge badge-blue">
                Propensity: {{ (rec.plan_propensity * 100).toFixed(1) }}%
              </span>
              <a [routerLink]="['/products', rec.plan_id]" class="view-link">View Plan Spec &rarr;</a>
            </div>
          </div>
        </div>
      </div>

      <!-- All Evaluated Plans Comparison -->
      <div class="section-container">
        <h2 class="section-heading">All 15 Evaluated Plans</h2>

        <div class="table-card">
          <div class="table-container">
            <table>
              <thead>
                <tr>
                  <th>Plan ID</th>
                  <th>Category</th>
                  <th>Plan Name</th>
                  <th>Eligibility</th>
                  <th>ICP Fit</th>
                  <th>Propensity</th>
                  <th>Final Score</th>
                  <th>Status / Failed Rules</th>
                </tr>
              </thead>
              <tbody>
                <tr *ngFor="let p of analysis?.plan_results">
                  <td class="font-mono">{{ p.plan_id }}</td>
                  <td><span class="category-pill">{{ p.category }}</span></td>
                  <td><strong>{{ p.plan_name }}</strong></td>
                  <td>
                    <span
                      class="badge"
                      [ngClass]="{
                        'badge-green': p.eligibility === 'eligible',
                        'badge-yellow': p.eligibility === 'needs_information',
                        'badge-red': p.eligibility === 'ineligible'
                      }"
                    >
                      {{ p.eligibility }}
                    </span>
                  </td>
                  <td class="font-mono">{{ (p.icp_score * 100).toFixed(0) }}%</td>
                  <td class="font-mono">
                    {{ p.plan_propensity !== null ? (p.plan_propensity * 100).toFixed(1) + '%' : 'N/A' }}
                  </td>
                  <td class="font-mono text-green">
                    <strong>{{ (p.final_rank_score * 100).toFixed(1) }}</strong>
                  </td>
                  <td class="rationale-cell">
                    <span *ngIf="p.failed_rules.length > 0" class="text-red">
                      Failed: {{ p.failed_rules.join('; ') }}
                    </span>
                    <span *ngIf="p.missing_rules.length > 0" class="text-yellow">
                      Missing: {{ p.missing_rules.join('; ') }}
                    </span>
                    <span *ngIf="p.eligibility === 'eligible'" class="text-secondary">
                      Eligible & fully evaluated
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Raw JSON Inspector -->
      <div class="section-container">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
          <h2 class="section-heading" style="margin: 0;">Full Customer Analysis JSON Payload</h2>
          <button (click)="showJson = !showJson" class="btn-secondary">
            {{ showJson ? 'Hide JSON' : 'Inspect JSON' }}
          </button>
        </div>

        <pre *ngIf="showJson" class="json-viewer">{{ analysisJson }}</pre>
      </div>
    </div>
  `,
  styles: [`
    .breadcrumb {
      margin-bottom: 16px;
      font-size: 13px;
    }
    .header-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      padding: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
    }
    .header-main {
      display: flex;
      align-items: center;
      gap: 16px;
    }
    .avatar {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      color: var(--brand-green);
    }
    .customer-name {
      font-size: 20px;
      font-weight: 600;
    }
    .meta-row {
      color: var(--text-secondary);
      font-size: 13px;
      margin-top: 2px;
    }
    .alert-banner {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 16px;
      border-radius: var(--radius-md);
      margin-bottom: 20px;
      font-size: 13px;
    }
    .alert-danger {
      background-color: rgba(248, 81, 73, 0.15);
      border: 1px solid rgba(248, 81, 73, 0.4);
      color: #f85149;
    }
    .alert-warning {
      background-color: rgba(210, 153, 34, 0.15);
      border: 1px solid rgba(210, 153, 34, 0.4);
      color: #e3b341;
    }
    .grid-2col {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
      gap: 20px;
      margin-bottom: 24px;
    }
    .card-title {
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--border-default);
      padding-bottom: 8px;
    }
    .info-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .info-item {
      display: flex;
      justify-content: space-between;
      font-size: 13px;
    }
    .info-label {
      color: var(--text-secondary);
    }
    .info-val {
      font-weight: 500;
    }
    .section-container {
      margin-top: 32px;
    }
    .section-heading {
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 14px;
    }
    .rec-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 16px;
    }
    .rec-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-top: 3px solid var(--brand-green);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .rec-header {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 12px;
    }
    .rank-badge {
      background-color: var(--brand-green);
      color: #ffffff;
      font-weight: 700;
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 4px;
    }
    .rec-title {
      font-size: 14px;
      font-weight: 600;
    }
    .rec-score {
      margin-left: auto;
      text-align: right;
    }
    .score-num {
      font-size: 18px;
      font-weight: 700;
      color: var(--brand-green);
      display: block;
    }
    .score-label {
      font-size: 10px;
      color: var(--text-secondary);
      text-transform: uppercase;
    }
    .rec-explanation {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.45;
      margin-bottom: 14px;
    }
    .rec-footer {
      display: flex;
      align-items: center;
      gap: 8px;
      border-top: 1px solid var(--border-muted);
      padding-top: 12px;
    }
    .view-link {
      margin-left: auto;
      font-size: 12px;
      color: var(--accent-blue);
    }
    .tag {
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 11px;
      font-family: var(--font-mono);
    }
  `],
})
export class CustomerDetailComponent implements OnInit {
  api = inject(ApiService);
  private route = inject(ActivatedRoute);

  customer: Customer | null = null;
  analysis: CustomerAnalysis | null = null;
  showJson = false;

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id') || 'C001';
    this.api.getCustomer(id).subscribe((c) => (this.customer = c));
    this.api.getCustomerAnalysis(id).subscribe((a) => (this.analysis = a));
  }

  get analysisJson(): string {
    return this.analysis ? JSON.stringify(this.analysis, null, 2) : '';
  }
}

