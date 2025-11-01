using Microsoft.Extensions.Logging;
using HostingMauiApp = Microsoft.Maui.Hosting.MauiApp;

namespace UnihockeyStats.MauiApp;

public static class MauiProgram
{
	public static HostingMauiApp CreateMauiApp()
	{
		var builder = HostingMauiApp.CreateBuilder();
		builder
			.UseMauiApp<App>()
			.ConfigureFonts(fonts =>
			{
				fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
				fonts.AddFont("OpenSans-Semibold.ttf", "OpenSansSemibold");
			});

#if DEBUG
		builder.Logging.AddDebug();
#endif

		return builder.Build();
	}
}
