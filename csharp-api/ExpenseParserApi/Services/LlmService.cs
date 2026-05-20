using System.Text;
using System.Text.Json;

namespace ExpenseParserApi.Services;

public class LlmService
{
    private readonly HttpClient _http;
    private readonly string _parseUrl;

    public LlmService(HttpClient http, IConfiguration config)
    {
        _http = http;
        var baseUrl = config["PythonService:BaseUrl"] ?? "http://127.0.0.1:8000";
        _parseUrl = $"{baseUrl}/parse";
    }

    public async Task<Expense?> ParseExpense(string input)
    {
        var content = new StringContent(
            JsonSerializer.Serialize(new { input_text = input }),
            Encoding.UTF8,
            "application/json"
        );

        var response = await _http.PostAsync(_parseUrl, content);

        if (!response.IsSuccessStatusCode)
            return null;

        var json = await response.Content.ReadAsStringAsync();

        Expense? expense;

        try
        {
            expense = JsonSerializer.Deserialize<Expense>(
                json,
                new JsonSerializerOptions { PropertyNameCaseInsensitive = true }
            );
        }
        catch
        {
            return null;
        }

        if (!ExpenseValidator.IsValid(expense))
            return null;

        expense!.RawInput = input;
        return expense;
    }
}
