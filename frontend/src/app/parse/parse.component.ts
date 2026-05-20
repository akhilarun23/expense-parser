import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatChipsModule } from '@angular/material/chips';
import { MatDividerModule } from '@angular/material/divider';
import { CommonModule, DecimalPipe } from '@angular/common';
import { ExpenseService } from '../services/expense.service';
import { Expense } from '../models/expense.model';

@Component({
  selector: 'app-parse',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatChipsModule,
    MatDividerModule,
    DecimalPipe,
  ],
  templateUrl: './parse.component.html',
  styleUrl: './parse.component.scss',
})
export class ParseComponent {
  private readonly expenseService = inject(ExpenseService);

  inputText = '';
  loading = signal(false);
  result = signal<Expense | null>(null);
  error = signal<string | null>(null);

  readonly examples = [
    'Spent $45 on lunch at Chipotle yesterday',
    'Bought office supplies at Staples for $23.50',
    'Uber ride to airport last Friday, $38',
    'Coffee at Starbucks this morning, $6.75',
  ];

  submit() {
    if (!this.inputText.trim()) return;
    this.loading.set(true);
    this.result.set(null);
    this.error.set(null);

    this.expenseService.parseExpense(this.inputText.trim()).subscribe({
      next: (expense) => {
        this.result.set(expense);
        this.loading.set(false);
      },
      error: (err: HttpErrorResponse) => {
        this.error.set(err.error || 'Failed to parse expense. Please try again.');
        this.loading.set(false);
      },
    });
  }

  useExample(text: string) {
    this.inputText = text;
  }

  categoryIcon(category: string | null): string {
    switch (category) {
      case 'Food': return 'restaurant';
      case 'Travel': return 'flight';
      case 'Office': return 'business_center';
      case 'Misc': return 'category';
      default: return 'receipt';
    }
  }

  confidenceLabel(score: number | null): string {
    if (score === null) return 'Unknown';
    if (score >= 0.85) return 'High';
    if (score >= 0.5) return 'Medium';
    return 'Low';
  }

  confidenceColor(score: number | null): string {
    if (score === null) return '';
    if (score >= 0.85) return 'confidence-high';
    if (score >= 0.5) return 'confidence-medium';
    return 'confidence-low';
  }
}
