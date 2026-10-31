import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { ApiService } from '../core/services/api.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  template: `
    <header class="navbar">
      <div class="nav-left">
        <a routerLink="/overview" class="brand">
          <svg class="brand-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
          <span class="brand-title">LeadMatch AI</span>
          <span class="brand-badge">SDR Engine</span>
        </a>

        <nav class="nav-tabs">
          <a routerLink="/overview" routerLinkActive="active" class="nav-tab">
            <svg class="tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="7" height="7"></rect>
              <rect x="14" y="3" width="7" height="7"></rect>
              <rect x="14" y="14" width="7" height="7"></rect>
              <rect x="3" y="14" width="7" height="7"></rect>
            </svg>
            Overview
          </a>

          <a routerLink="/customers" routerLinkActive="active" class="nav-tab">
            <svg class="tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
            Customer Explorer
          </a>

          <a routerLink="/products" routerLinkActive="active" class="nav-tab">
            <svg class="tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
            </svg>
            Product Catalogue
          </a>

          <a routerLink="/models" routerLinkActive="active" class="nav-tab">
            <svg class="tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
            </svg>
            Model Diagnostics
          </a>
        </nav>
      </div>

      <div class="nav-right">
        <a [href]="api.getDownloadUrl('analysis')" class="download-link" title="Export full analysis JSON" download>
          <svg class="action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="7 10 12 15 17 10"></polyline>
            <line x1="12" y1="15" x2="12" y2="3"></line>
          </svg>
          Export JSON
        </a>
      </div>
    </header>
  `,
  styles: [`
    .navbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 0 24px;
      height: 56px;
      background-color: var(--bg-surface);
      border-bottom: 1px solid var(--border-default);
      position: sticky;
      top: 0;
      z-index: 100;
    }
    .nav-left {
      display: flex;
      align-items: center;
      gap: 32px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 8px;
      text-decoration: none;
      color: var(--text-primary);
    }
    .brand-icon {
      width: 20px;
      height: 20px;
      color: var(--brand-green);
    }
    .brand-title {
      font-weight: 600;
      font-size: 15px;
      letter-spacing: -0.2px;
    }
    .brand-badge {
      font-size: 10px;
      font-family: var(--font-mono);
      background-color: var(--bg-overlay);
      color: var(--text-secondary);
      border: 1px solid var(--border-default);
      padding: 1px 6px;
      border-radius: 10px;
    }
    .nav-tabs {
      display: flex;
      align-items: center;
      gap: 4px;
    }
    .nav-tab {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: var(--radius-md);
      color: var(--text-secondary);
      font-size: 13px;
      font-weight: 500;
      text-decoration: none;
      transition: all 0.15s ease;
    }
    .nav-tab:hover {
      color: var(--text-primary);
      background-color: var(--bg-overlay);
      text-decoration: none;
    }
    .nav-tab.active {
      color: var(--text-primary);
      background-color: var(--bg-overlay);
      border-bottom: 2px solid var(--brand-green);
      border-radius: var(--radius-md) var(--radius-md) 0 0;
    }
    .tab-icon, .action-icon {
      width: 15px;
      height: 15px;
    }
    .download-link {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      background-color: var(--bg-overlay);
      border: 1px solid var(--border-default);
      border-radius: var(--radius-md);
      color: var(--text-primary);
      font-size: 12px;
      font-weight: 500;
      text-decoration: none;
      transition: all 0.15s ease;
    }
    .download-link:hover {
      border-color: var(--text-secondary);
      text-decoration: none;
    }
  `],
})
export class NavbarComponent {
  api = inject(ApiService);
}

