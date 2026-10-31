import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { CustomerSummary } from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-customer-list',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="page-header">
      <div>
        <h1 class="page-title">Customer Lead Directory</h1>
        <p class="page-subtitle">Enriched mock customer profiles evaluated against insurance catalogue</p>
      </div>

      <a [href]="api.getDownloadUrl('customers')" class="btn-secondary" download>
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
          <polyline points="7 10 12 15 17 10"></polyline>
          <line x1="12" y1="15" x2="12" y2="3"></line>
        </svg>
        Download Customers JSON
      </a>
    </div>

    <div class="table-card">
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th style="width: 100px;">ID</th>
              <th style="width: 180px;">Prospect Name</th>
              <th style="width: 140px;">City</th>
              <th style="width: 160px;">Occupation</th>
              <th style="width: 110px;">Income</th>
              <th style="width: 110px;">Budget</th>
              <th style="width: 180px;">Expressed Interest</th>
              <th style="width: 110px;">Suitability</th>
              <th style="width: 100px;">Contact</th>
              <th style="width: 90px; text-align: right;">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let c of customers">
              <td class="font-mono">{{ c.customer_id }}</td>
              <td>
                <a [routerLink]="['/customers', c.customer_id]" class="cust-name">
                  <strong>{{ c.name }}</strong>
                </a>
                <div class="email-text">{{ c.email }}</div>
              </td>
              <td>{{ c.city || 'Unknown' }}</td>
              <td>{{ c.occupation || 'Not disclosed' }}</td>
              <td class="font-mono">{{ c.income_band || 'N/A' }}</td>
              <td class="font-mono">
                {{ c.budget ? '₹' + c.budget.toLocaleString() : 'N/A' }}
              </td>
              <td>
                <div class="interest-tags">
                  <span *ngFor="let cat of c.interests" class="tag">{{ cat }}</span>
                </div>
              </td>
              <td>
                <span
                  class="badge"
                  [ngClass]="{
                    'badge-green': c.top_fit === 'High',
                    'badge-yellow': c.top_fit === 'Medium',
                    'badge-red': c.top_fit === 'Low' || c.top_fit === 'Pending'
                  }"
                >
                  {{ c.top_fit }}
                </span>
              </td>
              <td>
                <span *ngIf="c.opted_out" class="badge badge-red">Opted Out</span>
                <span *ngIf="!c.opted_out" class="badge badge-blue">{{ c.recommended_channel }}</span>
              </td>
              <td style="text-align: right;">
                <a [routerLink]="['/customers', c.customer_id]" class="view-btn">
                  Inspect &rarr;
                </a>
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
    .table-card {
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      overflow: hidden;
    }
    .font-mono { font-family: var(--font-mono); }
    .cust-name {
      color: var(--text-primary);
      text-decoration: none;
    }
    .cust-name:hover {
      color: var(--accent-blue);
    }
    .email-text {
      font-size: 11px;
      color: var(--text-secondary);
    }
    .interest-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
    .tag {
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      border-radius: 10px;
      padding: 1px 6px;
      font-size: 11px;
      font-family: var(--font-mono);
      color: var(--text-secondary);
    }
    .view-btn {
      color: var(--brand-green);
      font-size: 12px;
      font-weight: 600;
      text-decoration: none;
    }
    .view-btn:hover {
      text-decoration: underline;
    }
  `],
})
export class CustomerListComponent implements OnInit {
  api = inject(ApiService);
  customers: CustomerSummary[] = [];

  ngOnInit(): void {
    this.api.getCustomers().subscribe((res) => (this.customers = res));
  }
}

