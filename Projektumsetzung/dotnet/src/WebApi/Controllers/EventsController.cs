using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class EventsController : ControllerBase
{
    private readonly IEventService _eventService;

    public EventsController(IEventService eventService)
    {
        _eventService = eventService;
    }

    [HttpGet("game/{gameId}")]
    public async Task<ActionResult<IEnumerable<EventDto>>> GetEventsByGameId(int gameId, CancellationToken cancellationToken = default)
    {
        var events = await _eventService.GetEventsByGameIdAsync(gameId, cancellationToken);
        return Ok(events);
    }

    [HttpGet("game/{gameId}/since")]
    public async Task<ActionResult<IEnumerable<EventDto>>> GetEventsByGameIdSince(
        int gameId, 
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var events = await _eventService.GetEventsByGameIdSinceAsync(gameId, since, cancellationToken);
        return Ok(events);
    }

    [HttpGet("{id}")]
    public async Task<ActionResult<EventDto>> GetEvent(int id, CancellationToken cancellationToken = default)
    {
        var eventEntity = await _eventService.GetEventByIdAsync(id, cancellationToken);
        if (eventEntity == null)
            return NotFound();

        return Ok(eventEntity);
    }

    [HttpPost]
    public async Task<ActionResult<EventDto>> CreateEvent([FromBody] CreateEventDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var eventEntity = await _eventService.CreateEventAsync(dto, cancellationToken);
            return CreatedAtAction(nameof(GetEvent), new { id = eventEntity.Id }, eventEntity);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    [HttpPut("{id}")]
    public async Task<ActionResult<EventDto>> UpdateEvent(int id, [FromBody] UpdateEventDto dto, CancellationToken cancellationToken = default)
    {
        try
        {
            var eventEntity = await _eventService.UpdateEventAsync(id, dto, cancellationToken);
            return Ok(eventEntity);
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpDelete("{id}")]
    public async Task<ActionResult> DeleteEvent(int id, CancellationToken cancellationToken = default)
    {
        try
        {
            await _eventService.DeleteEventAsync(id, cancellationToken);
            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return NotFound(ex.Message);
        }
    }

    [HttpGet("sync")]
    public async Task<ActionResult<IEnumerable<EventDto>>> GetUpdatedEventsSince(
        [FromQuery] DateTime since, 
        CancellationToken cancellationToken = default)
    {
        var events = await _eventService.GetUpdatedEventsSinceAsync(since, cancellationToken);
        return Ok(events);
    }
}

