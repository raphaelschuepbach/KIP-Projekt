using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Enums;
using UnihockeyStats.Infrastructure.Pdf;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class GamesController : ControllerBase
{
    private readonly IGameService _gameService;
    private readonly IStatisticsService _statisticsService;
    private readonly IPdfReportService _pdfReportService;

    public GamesController(
        IGameService gameService,
        IStatisticsService statisticsService,
        IPdfReportService pdfReportService)
    {
        _gameService = gameService;
        _statisticsService = statisticsService;
        _pdfReportService = pdfReportService;
    }

    [HttpGet]
    public async Task<ActionResult<IEnumerable<GameDto>>> GetAllGames(CancellationToken cancellationToken = default)
    {
        var games = await _gameService.GetAllGamesAsync(cancellationToken);
        return Ok(games);
    }

    [HttpGet("{id}")]
    public async Task<ActionResult<GameDto>> GetGame(int id, CancellationToken cancellationToken = default)
    {
        var game = await _gameService.GetGameByIdAsync(id, cancellationToken);
        if (game == null)
            return NotFound();

        return Ok(game);
    }

    [HttpGet("live")]
    public async Task<ActionResult<GameDto>> GetLiveGame(CancellationToken cancellationToken = default)
    {
        var game = await _gameService.GetLiveGameAsync(cancellationToken);
        if (game == null)
            return NoContent();

        return Ok(game);
    }

    [HttpPost]
    public async Task<ActionResult<GameDto>> CreateGame([FromBody] CreateGameDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var game = await _gameService.CreateGameAsync(dto, cancellationToken);
            return CreatedAtAction(nameof(GetGame), new { id = game.Id }, game);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    [HttpPost("{id}/start")]
    public async Task<ActionResult<GameDto>> StartGame(int id, CancellationToken cancellationToken = default)
    {
        try
        {
            var game = await _gameService.StartGameAsync(id, cancellationToken);
            return Ok(game);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpPost("{id}/period/start")]
    public async Task<ActionResult<GameDto>> StartPeriod(int id, [FromBody] StartPeriodDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var game = await _gameService.StartPeriodAsync(id, dto.Period, cancellationToken);
            return Ok(game);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpPost("{id}/period/stop")]
    public async Task<ActionResult<GameDto>> StopPeriod(int id, [FromBody] StopPeriodDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var game = await _gameService.StopPeriodAsync(id, dto.Period, cancellationToken);
            return Ok(game);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpPost("{id}/end")]
    public async Task<ActionResult<GameDto>> EndGame(int id, CancellationToken cancellationToken = default)
    {
        try
        {
            var game = await _gameService.EndGameAsync(id, cancellationToken);
            
            // Generate PDF report in background
            _ = Task.Run(async () =>
            {
                try
                {
                    var statistics = await _statisticsService.GetStatisticsAsync(id, cancellationToken);
                    await _pdfReportService.GenerateGameReportAsync(game, statistics, cancellationToken);
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"Error generating PDF report for game {id}: {ex.Message}");
                }
            }, cancellationToken);
            
            return Ok(game);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpDelete("{id}")]
    public async Task<ActionResult> DeleteGame(int id, CancellationToken cancellationToken = default)
    {
        try
        {
            await _gameService.DeleteGameAsync(id, cancellationToken);
            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpGet("sync")]
    public async Task<ActionResult<IEnumerable<GameDto>>> GetUpdatedGamesSince(
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var games = await _gameService.GetUpdatedGamesSinceAsync(since, cancellationToken);
        return Ok(games);
    }

    [HttpGet("finished")]
    public async Task<ActionResult<IEnumerable<GameDto>>> GetFinishedGames(CancellationToken cancellationToken = default)
    {
        var games = await _gameService.GetFinishedGamesAsync(cancellationToken);
        return Ok(games);
    }

    [HttpGet("{id}/report")]
    public async Task<ActionResult> GetGameReport(int id, CancellationToken cancellationToken = default)
    {
        if (!_pdfReportService.ReportExists(id))
        {
            return NotFound("PDF-Bericht für dieses Spiel wurde noch nicht generiert.");
        }

        var reportBytes = _pdfReportService.GetReportBytes(id);
        if (reportBytes == null)
        {
            return NotFound("PDF-Bericht konnte nicht geladen werden.");
        }

        return File(reportBytes, "application/pdf", $"game_{id}_report.pdf");
    }
}

public class StartPeriodDto
{
    public Period Period { get; set; }
}

public class StopPeriodDto
{
    public Period Period { get; set; }
}

