using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.Repositories;

public class EventRepository : IEventRepository
{
    private readonly UnihockeyDbContext _context;

    public EventRepository(UnihockeyDbContext context)
    {
        _context = context;
    }

    public async Task<IEnumerable<Event>> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default)
    {
        return await _context.Events
            .Where(e => e.GameId == gameId && !e.IsDeleted)
            .Include(e => e.Player)
            .OrderBy(e => e.GameTimeSeconds)
            .ToListAsync(cancellationToken);
    }

    public async Task<IEnumerable<Event>> GetByGameIdSinceAsync(int gameId, DateTime since, CancellationToken cancellationToken = default)
    {
        return await _context.Events
            .Where(e => e.GameId == gameId && e.UpdatedAtUtc > since && !e.IsDeleted)
            .Include(e => e.Player)
            .OrderBy(e => e.GameTimeSeconds)
            .ToListAsync(cancellationToken);
    }

    public async Task<Event?> GetByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        return await _context.Events
            .Include(e => e.Player)
            .FirstOrDefaultAsync(e => e.Id == id && !e.IsDeleted, cancellationToken);
    }

    public async Task<Event> CreateAsync(Event eventEntity, CancellationToken cancellationToken = default)
    {
        _context.Events.Add(eventEntity);
        await _context.SaveChangesAsync(cancellationToken);
        return eventEntity;
    }

    public async Task<Event> UpdateAsync(Event eventEntity, CancellationToken cancellationToken = default)
    {
        _context.Events.Update(eventEntity);
        await _context.SaveChangesAsync(cancellationToken);
        return eventEntity;
    }

    public async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        var eventEntity = await GetByIdAsync(id, cancellationToken);
        if (eventEntity != null)
        {
            eventEntity.IsDeleted = true;
            await _context.SaveChangesAsync(cancellationToken);
        }
    }

    public async Task<IEnumerable<Event>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        return await _context.Events
            .Where(e => e.UpdatedAtUtc > since)
            .Include(e => e.Player)
            .OrderBy(e => e.UpdatedAtUtc)
            .ToListAsync(cancellationToken);
    }
}

