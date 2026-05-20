public static class ExpenseValidator
{
    private static readonly HashSet<string> ValidCategories =
        new(StringComparer.OrdinalIgnoreCase) { "Travel", "Food", "Office", "Misc" };

    public static bool IsValid(Expense? expense)
    {
        if (expense == null) return false;
        if (expense.Amount == null || expense.Amount <= 0) return false;
        if (string.IsNullOrWhiteSpace(expense.Vendor)) return false;
        if (expense.Category == null || !ValidCategories.Contains(expense.Category)) return false;
        return true;
    }
}