public class Expense
{
    public int Id { get; set; }
    public double? Amount { get; set; }
    public string? Category { get; set; }
    public string? Vendor { get; set; }
    public DateTime? Date { get; set; }
    public string? Description { get; set; }
    public double? ConfidenceScore { get; set; }
    public string? RawInput { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}
