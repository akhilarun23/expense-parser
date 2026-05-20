import { Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule, DecimalPipe, DatePipe } from '@angular/common';
import { MatTableModule } from '@angular/material/table';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatChipsModule } from '@angular/material/chips';
import { MatTooltipModule } from '@angular/material/tooltip';
import { MatSortModule, Sort } from '@angular/material/sort';
import { ExpenseService } from '../services/expense.service';
import { Expense } from '../models/expense.model';

@Component({
  selector: 'app-history',
  standalone: true,
  imports: [
    CommonModule,
    DecimalPipe,
    DatePipe,
    MatTableModule,
    MatCardModule,
    MatIconModule,
    MatButtonModule,
    MatProgressSpinnerModule,
    MatChipsModule,
    MatTooltipModule,
    MatSortModule,
  ],
  templateUrl: './history.component.html',
  styleUrl: './history.component.scss',
})
export class HistoryComponent implements OnInit {
  private readonly expenseService = inject(ExpenseService);

  expenses = signal<Expense[]>([]);
  loading = signal(true);
  error = signal<string | null>(null);

  readonly displayedColumns = ['date', 'amount', 'category', 'vendor', 'description', 'confidence'];

  ngOnInit() {
    this.load();
  }

  load() {
    this.loading.set(true);
    this.error.set(null);
    this.expenseService.getAll().subscribe({
      next: (data) => {
        this.expenses.set(data);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Could not load expenses. Is the API running?');
        this.loading.set(false);
      },
    });
  }

  categoryIcon(category: string | null): string {
    switch (category) {
      case 'Food': return 'restaurant';
      case 'Travel': return 'flight';
      case 'Office': return 'business_center';
      default: return 'category';
    }
  }

  categoryClass(category: string | null): string {
    return `chip-${(category ?? 'misc').toLowerCase()}`;
  }

  confidenceBar(score: number | null): number {
    return Math.round((score ?? 0) * 100);
  }

  get totalSpent(): number {
    return this.expenses().reduce((sum, e) => sum + (e.amount ?? 0), 0);
  }

  get byCategory(): Record<string, number> {
    return this.expenses().reduce((acc, e) => {
      const cat = e.category ?? 'Misc';
      acc[cat] = (acc[cat] ?? 0) + (e.amount ?? 0);
      return acc;
    }, {} as Record<string, number>);
  }

  categoryEntries(): [string, number][] {
    return Object.entries(this.byCategory).sort((a, b) => b[1] - a[1]);
  }
}
