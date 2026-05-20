import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Expense } from '../models/expense.model';

@Injectable({ providedIn: 'root' })
export class ExpenseService {
  private readonly http = inject(HttpClient);
  private readonly apiBase = 'http://localhost:5004/api/expense';

  parseExpense(text: string): Observable<Expense> {
    return this.http.post<Expense>(this.apiBase, JSON.stringify(text), {
      headers: { 'Content-Type': 'application/json' },
    });
  }

  getAll(): Observable<Expense[]> {
    return this.http.get<Expense[]>(this.apiBase);
  }

  getById(id: number): Observable<Expense> {
    return this.http.get<Expense>(`${this.apiBase}/${id}`);
  }
}
