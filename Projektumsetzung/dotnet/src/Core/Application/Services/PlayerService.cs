using AutoMapper;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.Services;

public class PlayerService : IPlayerService
{
    private readonly IPlayerRepository _playerRepository;
    private readonly IMapper _mapper;

    public PlayerService(IPlayerRepository playerRepository, IMapper mapper)
    {
        _playerRepository = playerRepository;
        _mapper = mapper;
    }

    public async Task<IEnumerable<PlayerDto>> GetAllPlayersAsync(CancellationToken cancellationToken = default)
    {
        var players = await _playerRepository.GetAllAsync(cancellationToken);
        return _mapper.Map<IEnumerable<PlayerDto>>(players);
    }

    public async Task<PlayerDto?> GetPlayerByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        var player = await _playerRepository.GetByIdAsync(id, cancellationToken);
        return player != null ? _mapper.Map<PlayerDto>(player) : null;
    }

    public async Task<PlayerDto> CreatePlayerAsync(CreatePlayerDto dto, CancellationToken cancellationToken = default)
    {
        var player = new Player
        {
            FirstName = dto.FirstName,
            LastName = dto.LastName,
            Number = dto.Number,
            Position = dto.Position
        };

        var createdPlayer = await _playerRepository.CreateAsync(player, cancellationToken);
        return _mapper.Map<PlayerDto>(createdPlayer);
    }

    public async Task<PlayerDto> UpdatePlayerAsync(int id, UpdatePlayerDto dto, CancellationToken cancellationToken = default)
    {
        var player = await _playerRepository.GetByIdAsync(id, cancellationToken);
        if (player == null)
            throw new ArgumentException($"Player with ID {id} not found");

        player.FirstName = dto.FirstName;
        player.LastName = dto.LastName;
        player.Number = dto.Number;
        player.Position = dto.Position;

        var updatedPlayer = await _playerRepository.UpdateAsync(player, cancellationToken);
        return _mapper.Map<PlayerDto>(updatedPlayer);
    }

    public async Task DeletePlayerAsync(int id, CancellationToken cancellationToken = default)
    {
        await _playerRepository.DeleteAsync(id, cancellationToken);
    }

    public async Task<IEnumerable<PlayerDto>> GetUpdatedPlayersSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        var players = await _playerRepository.GetUpdatedSinceAsync(since, cancellationToken);
        return _mapper.Map<IEnumerable<PlayerDto>>(players);
    }
}

