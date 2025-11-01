using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Infrastructure.ML;
using UnihockeyStats.Infrastructure.ML.Interfaces;
using UnihockeyStats.Infrastructure.ML.Services;
using UnihockeyStats.Infrastructure.Pdf;
using UnihockeyStats.Infrastructure.Persistence;
using UnihockeyStats.Infrastructure.Repositories;

namespace UnihockeyStats.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration configuration)
    {
        // Database
        services.AddDbContext<UnihockeyDbContext>(options =>
            options.UseSqlServer(
                configuration.GetConnectionString("DefaultConnection"),
                b => b.MigrationsAssembly(typeof(UnihockeyDbContext).Assembly.FullName)));

        // Repositories
        services.AddScoped<IPlayerRepository, PlayerRepository>();
        services.AddScoped<IGameRepository, GameRepository>();
        services.AddScoped<IEventRepository, EventRepository>();
        services.AddScoped<IGamePlayerRepository, GamePlayerRepository>();
        services.AddScoped<IGameTimerRepository, GameTimerRepository>();

        // ML Services
        services.AddSingleton<IPredictionService, OutcomePredictor>();
        services.AddScoped<ModelTrainingService>();

        // PDF Services
        services.AddSingleton<IPdfReportService, PdfReportService>();

        return services;
    }
}

