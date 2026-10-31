import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../core/services/api.service';
import { Settings } from '../../core/models/leadmatch.model';

@Component({
  selector: 'app-model-comparison',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="page-header">
      <div>
        <h1 class="page-title">Model Diagnostics & Parameter Tuning</h1>
        <p class="page-subtitle">Evaluation metrics, feature importances, and interactive scoring weights</p>
      </div>

      <div class="header-actions">
        <a [href]="api.getDownloadUrl('metrics')" class="btn-secondary" download>
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="7 10 12 15 17 10"></polyline>
            <line x1="12" y1="15" x2="12" y2="3"></line>
          </svg>
          Export Metrics JSON
        </a>
      </div>
    </div>

    <!-- Synthetic Data Disclaimer -->
    <div class="disclaimer-banner">
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="12" y1="16" x2="12" y2="12"></line>
        <line x1="12" y1="8" x2="12.01" y2="8"></line>
      </svg>
      <div>
        <strong>Synthetic Training Data Notice:</strong> Models are trained on a 500-customer simulated dataset with noisy logistic purchase outcomes. Propensity scores represent demonstration signals, not calibrated real-world probabilities.
      </div>
    </div>

    <!-- Metrics Tables (Task A & Task B) -->
    <div class="metrics-grid">
      <!-- Category Task Metrics -->
      <div class="card">
        <h2 class="card-title">Task A: Category Purchase Propensity</h2>
        <p class="card-subtitle">Binary classification: "Customer purchases in category within 90 days"</p>

        <div class="table-container" style="margin-top: 12px;">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>ROC-AUC</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1 Score</th>
                <th>Brier Loss</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let m of getCategoryMetricsList()">
                <td><strong>{{ formatModelName(m.model_name) }}</strong></td>
                <td class="font-mono text-green">{{ m.roc_auc !== null ? m.roc_auc.toFixed(3) : 'N/A' }}</td>
                <td class="font-mono">{{ m.precision !== null ? (m.precision * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.recall !== null ? (m.recall * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.f1 !== null ? (m.f1 * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.brier_score !== null ? m.brier_score.toFixed(3) : 'N/A' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Plan Task Metrics -->
      <div class="card">
        <h2 class="card-title">Task B: Plan Exposure Propensity</h2>
        <p class="card-subtitle">Conditional binary classification: "Customer purchases specific plan given exposure"</p>

        <div class="table-container" style="margin-top: 12px;">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>ROC-AUC</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1 Score</th>
                <th>Brier Loss</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let m of getPlanMetricsList()">
                <td><strong>{{ formatModelName(m.model_name) }}</strong></td>
                <td class="font-mono text-green">{{ m.roc_auc !== null ? m.roc_auc.toFixed(3) : 'N/A' }}</td>
                <td class="font-mono">{{ m.precision !== null ? (m.precision * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.recall !== null ? (m.recall * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.f1 !== null ? (m.f1 * 100).toFixed(1) + '%' : 'N/A' }}</td>
                <td class="font-mono">{{ m.brier_score !== null ? m.brier_score.toFixed(3) : 'N/A' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Feature Importances & Interactive Weight Tuning -->
    <div class="grid-2col" style="margin-top: 24px;">
      <!-- Feature Importance Bar Chart -->
      <div class="card">
        <h2 class="card-title">Random Forest Global Feature Importance</h2>
        <p class="card-subtitle">Relative contribution of predictive signals in category propensity</p>

        <div class="feature-list" style="margin-top: 16px;">
          <div *ngFor="let f of featureImportanceList" class="feature-row">
            <div class="feature-info">
              <span class="feature-name font-mono">{{ f.name }}</span>
              <span class="feature-val font-mono">{{ (f.value * 100).toFixed(1) }}%</span>
            </div>
            <div class="feature-bar-bg">
              <div class="feature-bar-fill" [style.width.%]="f.value * 100 * 2.5"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Interactive Settings & Weight Tuning -->
      <div class="card" *ngIf="settings">
        <h2 class="card-title">Dynamic ICP & Ranking Weights</h2>
        <p class="card-subtitle">Adjust scoring parameters to test sensitivity and re-rank all leads</p>

        <form (ngSubmit)="saveSettings()" style="margin-top: 16px;">
          <h3 class="weight-group-title">ICP SUITABILITY WEIGHTS</h3>
          <div class="slider-grid">
            <div class="slider-row">
              <label>Interest Match: <span class="font-mono">{{ settings.icp_weights.interest_match }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.icp_weights.interest_match" name="im" class="range-input">
            </div>

            <div class="slider-row">
              <label>Budget Alignment: <span class="font-mono">{{ settings.icp_weights.budget_alignment }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.icp_weights.budget_alignment" name="ba" class="range-input">
            </div>

            <div class="slider-row">
              <label>Cover Match: <span class="font-mono">{{ settings.icp_weights.cover_match }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.icp_weights.cover_match" name="cm" class="range-input">
            </div>

            <div class="slider-row">
              <label>Renewal Urgency: <span class="font-mono">{{ settings.icp_weights.renewal_timing }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.icp_weights.renewal_timing" name="rt" class="range-input">
            </div>
          </div>

          <h3 class="weight-group-title" style="margin-top: 20px;">FINAL RANKING COMPOSITION</h3>
          <div class="slider-grid">
            <div class="slider-row">
              <label>ICP Fit Weight: <span class="font-mono">{{ settings.ranking_weights.icp_score }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.ranking_weights.icp_score" name="rw_icp" class="range-input">
            </div>

            <div class="slider-row">
              <label>Category Propensity: <span class="font-mono">{{ settings.ranking_weights.category_propensity }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.ranking_weights.category_propensity" name="rw_cat" class="range-input">
            </div>

            <div class="slider-row">
              <label>Plan Propensity: <span class="font-mono">{{ settings.ranking_weights.plan_propensity }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.ranking_weights.plan_propensity" name="rw_pln" class="range-input">
            </div>

            <div class="slider-row">
              <label>Company Priority: <span class="font-mono">{{ settings.ranking_weights.company_priority }}</span></label>
              <input type="range" min="0" max="1" step="0.05" [(ngModel)]="settings.ranking_weights.company_priority" name="rw_cp" class="range-input">
            </div>
          </div>

          <div class="settings-actions">
            <button type="submit" class="btn-primary" [disabled]="saving">
              <span *ngIf="saving">Saving & Scoring...</span>
              <span *ngIf="!saving">Apply & Re-Analyse</span>
            </button>
            <button type="button" (click)="resetSettings()" class="btn-secondary" [disabled]="saving">
              Reset Defaults
            </button>
          </div>
        </form>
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
    .disclaimer-banner {
      display: flex;
      align-items: center;
      gap: 12px;
      background-color: var(--bg-surface);
      border: 1px solid var(--border-default);
      border-left: 3px solid var(--accent-blue);
      border-radius: var(--radius-md);
      padding: 12px 16px;
      font-size: 13px;
      color: var(--text-secondary);
      margin-bottom: 24px;
    }
    .disclaimer-banner strong {
      color: var(--text-primary);
    }
    .metrics-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
      gap: 20px;
    }
    .card-title {
      font-size: 14px;
      font-weight: 600;
    }
    .card-subtitle {
      font-size: 12px;
      color: var(--text-secondary);
      margin-top: 2px;
    }
    .font-mono { font-family: var(--font-mono); }
    .text-green { color: var(--brand-green); font-weight: 700; }

    .grid-2col {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
      gap: 20px;
    }
    .feature-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .feature-row {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .feature-info {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
    }
    .feature-name {
      color: var(--text-secondary);
    }
    .feature-val {
      font-weight: 600;
      color: var(--text-primary);
    }
    .feature-bar-bg {
      height: 6px;
      background-color: var(--bg-overlay);
      border-radius: 3px;
      overflow: hidden;
    }
    .feature-bar-fill {
      height: 100%;
      background-color: var(--brand-green);
      border-radius: 3px;
    }
    .weight-group-title {
      font-size: 11px;
      font-family: var(--font-mono);
      font-weight: 700;
      color: var(--text-secondary);
      letter-spacing: 0.5px;
      margin-bottom: 10px;
    }
    .slider-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14px;
    }
    .slider-row {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 12px;
      color: var(--text-secondary);
    }
    .range-input {
      accent-color: var(--brand-green);
      cursor: pointer;
    }
    .settings-actions {
      display: flex;
      gap: 12px;
      margin-top: 24px;
      border-top: 1px solid var(--border-default);
      padding-top: 16px;
    }
  `],
})
export class ModelComparisonComponent implements OnInit {
  api = inject(ApiService);
  metricsData: any = null;
  settings: Settings | null = null;
  saving = false;

  ngOnInit(): void {
    this.api.getModelMetrics().subscribe((m) => (this.metricsData = m));
    this.api.getSettings().subscribe((s) => (this.settings = s));
  }

  getCategoryMetricsList(): any[] {
    if (!this.metricsData || !this.metricsData.category_task) return [];
    return Object.values(this.metricsData.category_task);
  }

  getPlanMetricsList(): any[] {
    if (!this.metricsData || !this.metricsData.plan_task) return [];
    return Object.values(this.metricsData.plan_task);
  }

  get featureImportanceList(): { name: string; value: number }[] {
    if (!this.metricsData || !this.metricsData.feature_importance_rf_category) return [];
    const obj = this.metricsData.feature_importance_rf_category;
    return Object.entries(obj).map(([name, val]) => ({ name, value: Number(val) }));
  }

  formatModelName(name: string): string {
    if (name === 'random_forest') return 'Random Forest';
    if (name === 'logistic_regression') return 'Logistic Regression';
    if (name === 'decision_tree') return 'Decision Tree (CART)';
    return name;
  }

  saveSettings(): void {
    if (!this.settings) return;
    this.saving = true;
    this.api.updateSettings(this.settings).subscribe(() => {
      this.api.runAnalysis(this.settings!.default_model).subscribe(() => {
        this.saving = false;
      });
    });
  }

  resetSettings(): void {
    this.saving = true;
    this.api.resetSettings().subscribe((defaults) => {
      this.settings = defaults;
      this.api.runAnalysis(defaults.default_model).subscribe(() => {
        this.saving = false;
      });
    });
  }
}

