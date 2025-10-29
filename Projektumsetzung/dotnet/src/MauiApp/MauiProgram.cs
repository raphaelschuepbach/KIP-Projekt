using Microsoft.Extensions.Logging;
using UnihockeyStats.MauiApp.Services;
using UnihockeyStats.MauiApp.ViewModels;
using UnihockeyStats.MauiApp.Views;

namespace UnihockeyStats.MauiApp;

public static class MauiProgram
{
    public static MauiApp CreateMauiApp()
    {
        var builder = MauiApp.CreateBuilder();
        builder
            .UseMauiApp<App>()
            .ConfigureFonts(fonts =>
            {
                fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
            });

        builder.Services.AddMauiBlazorWebView();

#if DEBUG
        builder.Services.AddLogging(logging =>
        {
            logging.AddDebug();
        });
#endif

        // Services
        builder.Services.AddSingleton<ApiClient>();
        builder.Services.AddSingleton<SyncService>();
        builder.Services.AddSingleton<LocalDbService>();

        // ViewModels
        builder.Services.AddTransient<GameSetupViewModel>();
        builder.Services.AddTransient<GamePlayViewModel>();
        builder.Services.AddTransient<SettingsViewModel>();

        // Views
        builder.Services.AddTransient<GameSetupPage>();
        builder.Services.AddTransient<GamePlayPage>();
        builder.Services.AddTransient<SettingsPage>();

        return builder.Build();
    }
}
