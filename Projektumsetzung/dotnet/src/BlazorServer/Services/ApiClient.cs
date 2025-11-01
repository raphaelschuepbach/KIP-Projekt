using System.Text.Json;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;

namespace UnihockeyStats.BlazorServer.Services;

public class ApiClient
{
    private readonly HttpClient _httpClient;
    private readonly JsonSerializerOptions _jsonOptions;

    public ApiClient(HttpClient httpClient)
    {
        _httpClient = httpClient;
        _jsonOptions = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase
        };
    }

    // Players
    public async Task<IEnumerable<PlayerDto>> GetPlayersAsync(CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync("players", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<PlayerDto>>(json, _jsonOptions) ?? new List<PlayerDto>();
    }

    public async Task<PlayerDto?> GetPlayerAsync(int id, CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync($"players/{id}", cancellationToken);
        if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
            return null;
        
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<PlayerDto>(json, _jsonOptions);
    }

    // Games
    public async Task<IEnumerable<GameDto>> GetGamesAsync(CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync("games", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<GameDto>>(json, _jsonOptions) ?? new List<GameDto>();
    }

    public async Task<GameDto?> GetGameAsync(int id, CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync($"games/{id}", cancellationToken);
        if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
            return null;
        
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<GameDto>(json, _jsonOptions);
    }

    public async Task<GameDto?> GetLiveGameAsync(CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync("games/live", cancellationToken);
        if (response.StatusCode == System.Net.HttpStatusCode.NoContent)
            return null;
        
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<GameDto>(json, _jsonOptions);
    }

    public async Task<IEnumerable<GameDto>> GetFinishedGamesAsync(CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync("games/finished", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<GameDto>>(json, _jsonOptions) ?? new List<GameDto>();
    }

    // Events
    public async Task<IEnumerable<EventDto>> GetEventsByGameIdAsync(int gameId, CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync($"events/game/{gameId}", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<EventDto>>(json, _jsonOptions) ?? new List<EventDto>();
    }

    public async Task<IEnumerable<EventDto>> GetEventsByGameIdSinceAsync(int gameId, DateTime since, CancellationToken cancellationToken = default)
    {
        var sinceParam = since.ToString("O");
        var response = await _httpClient.GetAsync($"events/game/{gameId}/since?since={sinceParam}", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<EventDto>>(json, _jsonOptions) ?? new List<EventDto>();
    }

    // Statistics
    public async Task<StatisticsDto?> GetStatisticsAsync(int? gameId = null, CancellationToken cancellationToken = default)
    {
        var url = gameId.HasValue ? $"statistics/summary?gameId={gameId}" : "statistics/summary";
        var response = await _httpClient.GetAsync(url, cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<StatisticsDto>(json, _jsonOptions);
    }

    // Sync
    public async Task<IEnumerable<PlayerDto>> GetUpdatedPlayersSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        var sinceParam = since.ToString("O");
        var response = await _httpClient.GetAsync($"sync/players?since={sinceParam}", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<PlayerDto>>(json, _jsonOptions) ?? new List<PlayerDto>();
    }

    public async Task<IEnumerable<GameDto>> GetUpdatedGamesSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        var sinceParam = since.ToString("O");
        var response = await _httpClient.GetAsync($"sync/games?since={sinceParam}", cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<GameDto>>(json, _jsonOptions) ?? new List<GameDto>();
    }

    public async Task<IEnumerable<EventDto>> GetUpdatedEventsSinceAsync(DateTime since, int? gameId = null, CancellationToken cancellationToken = default)
    {
        var sinceParam = since.ToString("O");
        var url = gameId.HasValue ? $"sync/events?since={sinceParam}&gameId={gameId}" : $"sync/events?since={sinceParam}";
        var response = await _httpClient.GetAsync(url, cancellationToken);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        return JsonSerializer.Deserialize<IEnumerable<EventDto>>(json, _jsonOptions) ?? new List<EventDto>();
    }

    // Predictions
    public async Task<GameOutcomePredictionDto?> GetPredictionAsync(int gameId, CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.GetAsync($"predictions/game/{gameId}", cancellationToken);
            response.EnsureSuccessStatusCode();
            var json = await response.Content.ReadAsStringAsync(cancellationToken);
            return JsonSerializer.Deserialize<GameOutcomePredictionDto>(json, _jsonOptions);
        }
        catch
        {
            return null;
        }
    }

    // PDF Report
    public async Task<byte[]?> DownloadReportAsync(int gameId, CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await _httpClient.GetAsync($"games/{gameId}/report", cancellationToken);
            if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
                return null;
            
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsByteArrayAsync(cancellationToken);
        }
        catch
        {
            return null;
        }
    }
}

public class GameOutcomePredictionDto
{
    public bool IsAvailable { get; set; }
    public string? Message { get; set; }
    public float WinProbability { get; set; }
    public float LossProbability { get; set; }
    public bool PredictedWin { get; set; }
    public string Confidence { get; set; } = string.Empty;
}

