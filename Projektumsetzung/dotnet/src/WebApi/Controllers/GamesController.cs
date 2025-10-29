using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class GamesController : ControllerBase
{
    private readonly IGameService _gameService;

    public GamesController(IGameService gameService)
    {
        _gameService = gameService;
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
        // TODO: Implement PDF generation
        return NotFound("PDF generation not yet implemented");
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
