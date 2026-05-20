import { Routes } from '@angular/router';
import { ParseComponent } from './parse/parse.component';
import { HistoryComponent } from './history/history.component';

export const routes: Routes = [
  { path: '', redirectTo: 'parse', pathMatch: 'full' },
  { path: 'parse', component: ParseComponent },
  { path: 'history', component: HistoryComponent },
];
