using AutoMapper;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;

namespace UnihockeyStats.Core.Application.Services;

public class EventService : IEventService
{
    private readonly IEventRepository _eventRepository;
    private readonly IMapper _mapper;

    public EventService(IEventRepository eventRepository, IMapper mapper)
    {
        _eventRepository = eventRepository;
        _mapper = mapper;
    }

    public async Task<IEnumerable<EventDto>> GetEventsByGameIdAsync(int gameId, CancellationToken cancellationToken = default)
    {
        var events = await _eventRepository.GetByGameIdAsync(gameId, cancellationToken);
        return _mapper.Map<IEnumerable<EventDto>>(events);
    }

    public async Task<IEnumerable<EventDto>> GetEventsByGameIdSinceAsync(int gameId, DateTime since, CancellationToken cancellationToken = default)
    {
        var events = await _eventRepository.GetByGameIdSinceAsync(gameId, since, cancellationToken);
        return _mapper.Map<IEnumerable<EventDto>>(events);
    }

    public async Task<EventDto?> GetEventByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        var eventEntity = await _eventRepository.GetByIdAsync(id, cancellationToken);
        return eventEntity != null ? _mapper.Map<EventDto>(eventEntity) : null;
    }

    public async Task<EventDto> CreateEventAsync(CreateEventDto dto, CancellationToken cancellationToken = default)
    {
        var eventEntity = new Event
        {
            GameId = dto.GameId,
            PlayerId = dto.PlayerId,
            LineNumber = dto.LineNumber,
            Type = dto.Type,
            Period = dto.Period,
            GameTimeSeconds = dto.GameTimeSeconds,
            MetaJson = dto.MetaJson
        };

        var createdEvent = await _eventRepository.CreateAsync(eventEntity, cancellationToken);
        return _mapper.Map<EventDto>(createdEvent);
    }

    public async Task<EventDto> UpdateEventAsync(int id, UpdateEventDto dto, CancellationToken cancellationToken = default)
    {
        var eventEntity = await _eventRepository.GetByIdAsync(id, cancellationToken);
        if (eventEntity == null)
            throw new ArgumentException($"Event with ID {id} not found");

        eventEntity.PlayerId = dto.PlayerId;
        eventEntity.LineNumber = dto.LineNumber;
        eventEntity.Type = dto.Type;
        eventEntity.Period = dto.Period;
        eventEntity.GameTimeSeconds = dto.GameTimeSeconds;
        eventEntity.MetaJson = dto.MetaJson;

        var updatedEvent = await _eventRepository.UpdateAsync(eventEntity, cancellationToken);
        return _mapper.Map<EventDto>(updatedEvent);
    }

    public async Task DeleteEventAsync(int id, CancellationToken cancellationToken = default)
    {
        await _eventRepository.DeleteAsync(id, cancellationToken);
    }

    public async Task<IEnumerable<EventDto>> GetUpdatedEventsSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        var events = await _eventRepository.GetUpdatedSinceAsync(since, cancellationToken);
        return _mapper.Map<IEnumerable<EventDto>>(events);
    }
}

