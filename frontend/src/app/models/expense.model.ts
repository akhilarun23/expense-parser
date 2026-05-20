export interface Expense {
  id: number;
  amount: number | null;
  category: string | null;
  vendor: string | null;
  date: string | null;
  description: string | null;
  confidenceScore: number | null;
  rawInput: string | null;
  createdAt: string;
}
