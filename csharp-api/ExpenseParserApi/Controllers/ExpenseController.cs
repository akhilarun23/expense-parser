using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using ExpenseParserApi.Data;
using ExpenseParserApi.Services;

[ApiController]
[Route("api/expense")]
public class ExpenseController : ControllerBase
{
    private readonly LlmService _llm;
    private readonly ExpenseDbContext _db;

    public ExpenseController(LlmService llm, ExpenseDbContext db)
    {
        _llm = llm;
        _db = db;
    }

    [HttpPost]
    public async Task<IActionResult> Parse([FromBody] string input)
    {
        var result = await _llm.ParseExpense(input);

        if (result == null)
            return BadRequest("Invalid or unreliable output from parser");

        result.CreatedAt = DateTime.UtcNow;
        _db.Expenses.Add(result);
        await _db.SaveChangesAsync();

        return Ok(result);
    }

    [HttpGet]
    public async Task<IActionResult> GetAll()
    {
        var expenses = await _db.Expenses
            .OrderByDescending(e => e.CreatedAt)
            .ToListAsync();
        return Ok(expenses);
    }

    [HttpGet("{id:int}")]
    public async Task<IActionResult> GetById(int id)
    {
        var expense = await _db.Expenses.FindAsync(id);
        if (expense == null)
            return NotFound();
        return Ok(expense);
    }
}
