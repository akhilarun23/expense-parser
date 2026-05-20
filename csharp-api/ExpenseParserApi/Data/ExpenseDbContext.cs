using Microsoft.EntityFrameworkCore;

namespace ExpenseParserApi.Data;

public class ExpenseDbContext : DbContext
{
    public ExpenseDbContext(DbContextOptions<ExpenseDbContext> options) : base(options) { }

    public DbSet<Expense> Expenses => Set<Expense>();
}
