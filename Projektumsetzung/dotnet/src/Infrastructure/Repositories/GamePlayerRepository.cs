using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.Repositories;

public class GamePlayerRepository : IGamePlayerRepository
{
    private readonly UnihockeyDbContext _context;

    public GamePlayerRepository(UnihockeyDbContext context)
    {
        _context = context;
    }

    public async Task<IEnumerable<GamePlayer>> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default)
    {
        return await _context.GamePlayers
            .Where(gp => gp.GameId == gameId && !gp.IsDeleted)
            .Include(gp => gp.Player)
            .OrderBy(gp => gp.LineNumber)
            .ThenBy(gp => gp.Player!.Number)
            .ToListAsync(cancellationToken);
    }

    public async Task<GamePlayer> CreateAsync(GamePlayer gamePlayer, CancellationToken cancellationToken = default)
    {
        _context.GamePlayers.Add(gamePlayer);
        await _context.SaveChangesAsync(cancellationToken);
        return gamePlayer;
    }

    public async Task<GamePlayer> UpdateAsync(GamePlayer gamePlayer, CancellationToken cancellationToken = default)
    {
        _context.GamePlayers.Update(gamePlayer);
        await _context.SaveChangesAsync(cancellationToken);
        return gamePlayer;
    }

    public async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        var gamePlayer = await _context.GamePlayers
            .FirstOrDefaultAsync(gp => gp.Id == id && !gp.IsDeleted, cancellationToken);
        
        if (gamePlayer != null)
        {
            gamePlayer.IsDeleted = true;
            await _context.SaveChangesAsync(cancellationToken);
        }
    }

    public async Task<IEnumerable<GamePlayer>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        return await _context.GamePlayers
            .Where(gp => gp.UpdatedAtUtc > since)
            .Include(gp => gp.Player)
            .OrderBy(gp => gp.UpdatedAtUtc)
            .ToListAsync(cancellationToken);
    }
}

