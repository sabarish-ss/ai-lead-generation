import { Routes } from '@angular/router';
import { OverviewComponent } from './pages/overview/overview.component';
import { CustomerListComponent } from './pages/customers/customer-list.component';
import { CustomerDetailComponent } from './pages/customers/customer-detail.component';
import { ProductListComponent } from './pages/products/product-list.component';
import { ProductDetailComponent } from './pages/products/product-detail.component';
import { ModelComparisonComponent } from './pages/models/model-comparison.component';

export const routes: Routes = [
  { path: '', redirectTo: 'overview', pathMatch: 'full' },
  { path: 'overview', component: OverviewComponent },
  { path: 'customers', component: CustomerListComponent },
  { path: 'customers/:id', component: CustomerDetailComponent },
  { path: 'products', component: ProductListComponent },
  { path: 'products/:planId', component: ProductDetailComponent },
  { path: 'models', component: ModelComparisonComponent },
  { path: '**', redirectTo: 'overview' },
];
