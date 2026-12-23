import customtkinter as ctk


class DashboardMixin:
    def build_dashboard(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=16, pady=(12, 0))
        for column in range(4):
            bar.grid_columnconfigure(column, weight=1)

        cards = [
            ("Total Items", "#2468a0", "items"),
            ("Total Units", "#27834a", "units"),
            ("Stock Value", "#7651a6", "stock_value"),
            ("Low Stock Items", "#b83b36", "low_stock"),
        ]
        self.dashboard_values = {}
        for column, (title, color, key) in enumerate(cards):
            card = ctk.CTkFrame(bar, corner_radius=10, fg_color=color)
            card.grid(row=0, column=column, padx=6, sticky="ew")
            ctk.CTkLabel(card, text=title, text_color="white").pack(pady=(9, 1))
            value = ctk.CTkLabel(
                card, text="0", text_color="white",
                font=ctk.CTkFont(size=21, weight="bold")
            )
            value.pack(pady=(0, 9))
            self.dashboard_values[key] = value

    def refresh_dashboard(self):
        stats = self.db.get_statistics()
        self.dashboard_values["items"].configure(text=str(stats["items"]))
        self.dashboard_values["units"].configure(text=str(stats["units"]))
        self.dashboard_values["stock_value"].configure(text=f"{stats['stock_value']:,.2f}")
        self.dashboard_values["low_stock"].configure(text=str(stats["low_stock"]))

    def refresh_all(self):
        self.show_rows(self.db.get_all())
        self.refresh_dashboard()
