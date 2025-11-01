using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/sync")]
public class SyncController : ControllerBase
{
    private readonly IPlayerService _playerService;
    private readonly IGameService _gameService;
    private readonly IEventService _eventService;

    public SyncController(
        IPlayerService playerService,
        IGameService gameService,
        IEventService eventService)
    {
        _playerService = playerService;
        _gameService = gameService;
        _eventService = eventService;
    }

    [HttpGet("players")]
    public async Task<ActionResult<IEnumerable<PlayerDto>>> GetPlayersSince(
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var players = await _playerService.GetUpdatedPlayersSinceAsync(since, cancellationToken);
        return Ok(players);
    }

    [HttpGet("games")]
    public async Task<ActionResult<IEnumerable<GameDto>>> GetGamesSince(
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var games = await _gameService.GetUpdatedGamesSinceAsync(since, cancellationToken);
        return Ok(games);
    }

    [HttpGet("events")]
    public async Task<ActionResult<IEnumerable<EventDto>>> GetEventsSince(
        [FromQuery] DateTime since,
        [FromQuery] int? gameId = null,
        CancellationToken cancellationToken = default)
    {
        IEnumerable<EventDto> events;
        
        if (gameId.HasValue)
        {
            events = await _eventService.GetEventsByGameIdSinceAsync(gameId.Value, since, cancellationToken);
        }
        else
        {
            events = await _eventService.GetUpdatedEventsSinceAsync(since, cancellationToken);
        }
        
        return Ok(events);
    }
}

