using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class PlayersController : ControllerBase
{
    private readonly IPlayerService _playerService;

    public PlayersController(IPlayerService playerService)
    {
        _playerService = playerService;
    }

    [HttpGet]
    public async Task<ActionResult<IEnumerable<PlayerDto>>> GetAllPlayers(CancellationToken cancellationToken = default)
    {
        var players = await _playerService.GetAllPlayersAsync(cancellationToken);
        return Ok(players);
    }

    [HttpGet("{id}")]
    public async Task<ActionResult<PlayerDto>> GetPlayer(int id, CancellationToken cancellationToken = default)
    {
        var player = await _playerService.GetPlayerByIdAsync(id, cancellationToken);
        if (player == null)
            return NotFound();

        return Ok(player);
    }

    [HttpPost]
    public async Task<ActionResult<PlayerDto>> CreatePlayer([FromBody] CreatePlayerDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var player = await _playerService.CreatePlayerAsync(dto, cancellationToken);
            return CreatedAtAction(nameof(GetPlayer), new { id = player.Id }, player);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    [HttpPut("{id}")]
    public async Task<ActionResult<PlayerDto>> UpdatePlayer(int id, [FromBody] UpdatePlayerDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var player = await _playerService.UpdatePlayerAsync(id, dto, cancellationToken);
            return Ok(player);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpDelete("{id}")]
    public async Task<ActionResult> DeletePlayer(int id, CancellationToken cancellationToken = default)
    {
        try
        {
            await _playerService.DeletePlayerAsync(id, cancellationToken);
            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpGet("sync")]
    public async Task<ActionResult<IEnumerable<PlayerDto>>> GetUpdatedPlayersSince(
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var players = await _playerService.GetUpdatedPlayersSinceAsync(since, cancellationToken);
        return Ok(players);
    }
}

