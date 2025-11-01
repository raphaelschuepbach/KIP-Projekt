using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.Repositories;

public class PlayerRepository : IPlayerRepository
{
    private readonly UnihockeyDbContext _context;

    public PlayerRepository(UnihockeyDbContext context)
    {
        _context = context;
    }

    public async Task<IEnumerable<Player>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        return await _context.Players
            .Where(p => !p.IsDeleted)
            .OrderBy(p => p.Number)
            .ToListAsync(cancellationToken);
    }

    public async Task<Player?> GetByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        return await _context.Players
            .FirstOrDefaultAsync(p => p.Id == id && !p.IsDeleted, cancellationToken);
    }

    public async Task<Player> CreateAsync(Player player, CancellationToken cancellationToken = default)
    {
        _context.Players.Add(player);
        await _context.SaveChangesAsync(cancellationToken);
        return player;
    }

    public async Task<Player> UpdateAsync(Player player, CancellationToken cancellationToken = default)
    {
        _context.Players.Update(player);
        await _context.SaveChangesAsync(cancellationToken);
        return player;
    }

    public async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        var player = await GetByIdAsync(id, cancellationToken);
        if (player != null)
        {
            player.IsDeleted = true;
            await _context.SaveChangesAsync(cancellationToken);
        }
    }

    public async Task<IEnumerable<Player>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        return await _context.Players
            .Where(p => p.UpdatedAtUtc > since)
            .OrderBy(p => p.UpdatedAtUtc)
            .ToListAsync(cancellationToken);
    }
}

