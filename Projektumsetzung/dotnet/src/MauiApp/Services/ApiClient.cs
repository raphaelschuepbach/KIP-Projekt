using System.Text.Json;
using UnihockeyStats.Core.Application.DTOs;

namespace UnihockeyStats.MauiApp.Services;

public class ApiClient
{
    private readonly HttpClient _httpClient;
    private readonly JsonSerializerOptions _jsonOptions;
    private string _baseUrl = "https://localhost:7001/api/v1/";

    public ApiClient()
    {
        _httpClient = new HttpClient();
        _jsonOptions = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase
        };
        UpdateBaseUrl();
    }

    public string BaseUrl
    {
        get => _baseUrl;
        set
        {
            _baseUrl = value;
            UpdateBaseUrl();
        }
    }

    private void UpdateBaseUrl()
    {
        _httpClient.BaseAddress = new Uri(_baseUrl);
        _httpClient.DefaultRequestHeaders.Clear();
        _httpClient.DefaultRequestHeaders.Add("Accept", "application/json");
    }

    // Players
    public async Task<IEnumerable<PlayerDto>> GetPlayersAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.GetAsync("players", cancellationToken);
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<IEnumerable<PlayerDto>>(json, _jsonOptions) ?? new List<PlayerDto>();
        }
        catch
        {
            return new List<PlayerDto>();
        }
    }

    public async Task<PlayerDto?> CreatePlayerAsync(CreatePlayerDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var json = JsonSerializer.Serialize(dto, _jsonOptions);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            var response = await _httpClient.PostAsync("players", content, cancellationToken);
            response.EnsureSuccessStatusCode();
            var responseJson = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<PlayerDto>(responseJson, _jsonOptions);
        }
        catch
        {
            return null;
        }
    }

    // Games
    public async Task<GameDto?> GetLiveGameAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.GetAsync("games/live", cancellationToken);
            if (response.StatusCode == System.Net.HttpStatusCode.NoContent)
                return null;
            
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<GameDto>(json, _jsonOptions);
        }
        catch
        {
            return null;
        }
    }

    public async Task<GameDto?> CreateGameAsync(CreateGameDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var json = JsonSerializer.Serialize(dto, _jsonOptions);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            var response = await _httpClient.PostAsync("games", content, cancellationToken);
            response.EnsureSuccessStatusCode();
            var responseJson = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<GameDto>(responseJson, _jsonOptions);
        }
        catch
        {
            return null;
        }
    }

    public async Task<bool> StartGameAsync(int gameId, CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.PostAsync($"games/{gameId}/start", null, cancellationToken);
            return response.IsSuccessStatusCode;
        }
        catch
        {
            return false;
        }
    }

    public async Task<bool> EndGameAsync(int gameId, CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.PostAsync($"games/{gameId}/end", null, cancellationToken);
            return response.IsSuccessStatusCode;
        }
        catch
        {
            return false;
        }
    }

    // Events
    public async Task<EventDto?> CreateEventAsync(CreateEventDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var json = JsonSerializer.Serialize(dto, _jsonOptions);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            var response = await _httpClient.PostAsync("events", content, cancellationToken);
            response.EnsureSuccessStatusCode();
            var responseJson = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<EventDto>(responseJson, _jsonOptions);
        }
        catch
        {
            return null;
        }
    }

    public async Task<bool> DeleteEventAsync(int eventId, CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.DeleteAsync($"events/{eventId}", cancellationToken);
            return response.IsSuccessStatusCode;
        }
        catch
        {
            return false;
        }
    }

    // Sync
    public async Task<IEnumerable<PlayerDto>> GetUpdatedPlayersSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        try
        {
            var sinceParam = since.ToString("O");
            var response = await _httpClient.GetAsync($"sync/players?since={sinceParam}", cancellationToken);
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<IEnumerable<PlayerDto>>(json, _jsonOptions) ?? new List<PlayerDto>();
        }
        catch
        {
            return new List<PlayerDto>();
        }
    }

    public async Task<IEnumerable<GameDto>> GetUpdatedGamesSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        try
        {
            var sinceParam = since.ToString("O");
            var response = await _httpClient.GetAsync($"sync/games?since={sinceParam}", cancellationToken);
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<IEnumerable<GameDto>>(json, _jsonOptions) ?? new List<GameDto>();
        }
        catch
        {
            return new List<GameDto>();
        }
    }

    public async Task<IEnumerable<EventDto>> GetUpdatedEventsSinceAsync(DateTime since, int? gameId = null, CancellationToken cancellationToken = default)
    {
        try
        {
            var sinceParam = since.ToString("O");
            var url = gameId.HasValue ? $"sync/events?since={sinceParam}&gameId={gameId}" : $"sync/events?since={sinceParam}";
            var response = await _httpClient.GetAsync(url, cancellationToken);
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<IEnumerable<EventDto>>(json, _jsonOptions) ?? new List<EventDto>();
        }
        catch
        {
            return new List<EventDto>();
        }
    }
}
