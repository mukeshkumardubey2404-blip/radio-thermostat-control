"""
status_display.py
-----------------
Radio Thermostat Time Control — Iteration 1
Class: StatusDisplay

tkinter GUI that:
  - Shows current heating state (ON / OFF)
  - Shows current temperature
  - Shows active schedule slot
  - Allows user to enter, save, and delete schedule slots

Design Pattern: Observer (ConcreteObserver)
  Implements IObserver — updated by HeatingController when state changes.

Traceability: SD-F-01, SD-F-02, SD-F-03, SD-NF-01, SE-F-01, SE-F-02, SE-F-03
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from interfaces import IObserver
from schedule_manager import ScheduleManager
from heating_controller import HeatingController
from thermostat_simulator import ThermostatSimulator


class StatusDisplay(IObserver):
    """
    Main application window.

    Layout:
      ┌────────────────────────────────────┐
      │  STATUS PANEL  (heating, temp)      │
      ├────────────────────────────────────┤
      │  ADD SCHEDULE FORM                  │
      ├────────────────────────────────────┤
      │  SCHEDULE LIST  (with enable/del)   │
      └────────────────────────────────────┘
    """

    # Colour constants — avoids Magic Values anti-pattern
    COLOUR_HEATING = "#FF6B35"
    COLOUR_IDLE = "#4CAF50"
    COLOUR_BG = "#F5F5F5"
    COLOUR_PANEL = "#FFFFFF"
    COLOUR_HEADER = "#1F4E79"

    def __init__(self, root: tk.Tk,
                 controller: HeatingController,
                 manager: ScheduleManager):
        self._root = root
        self._controller = controller
        self._manager = manager

        # Register as Observer — SD-NF-01
        self._controller.register_observer(self)

        self._root.title("Radio Thermostat Time Control")
        self._root.geometry("700x750")
        self._root.configure(bg=self.COLOUR_BG)
        self._root.resizable(True, True)

        self._build_ui()
        self._refresh_slot_list()

    # ── IObserver implementation ──────────────────────────────────────

    def update(self, is_heating: bool, temperature: float,
               active_slot) -> None:
        """
        Called by HeatingController when state changes.
        Updates the status panel.

        Traceability: SD-F-01, SD-F-02, SD-F-03, SD-NF-01
        """
        # Schedule GUI updates on the main thread
        self._root.after(0, self._update_status_panel,
                         is_heating, temperature, active_slot)

    def _update_status_panel(self, is_heating: bool, temperature: float,
                              active_slot) -> None:
        """Perform the actual GUI update (runs on main thread)."""
        if is_heating:
            self._lbl_state.config(
                text="● HEATING", fg=self.COLOUR_HEATING)
        else:
            self._lbl_state.config(
                text="● IDLE", fg=self.COLOUR_IDLE)

        self._lbl_temp.config(text=f"{temperature:.1f} °C")

        if active_slot:
            slot_text = (
                f"{active_slot.start_time.strftime('%H:%M')} – "
                f"{active_slot.end_time.strftime('%H:%M')}  "
                f"@ {active_slot.temperature}°C"
            )
            self._lbl_slot.config(text=slot_text)
        else:
            self._lbl_slot.config(text="No active slot")

    # ── UI construction ───────────────────────────────────────────────

    def _build_ui(self) -> None:
        """Build the full UI layout."""
        self._build_header()
        self._build_status_panel()
        self._build_add_form()
        self._build_slot_list()

    def _build_header(self) -> None:
        header = tk.Frame(self._root, bg=self.COLOUR_HEADER, height=50)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="Radio Thermostat Time Control",
            bg=self.COLOUR_HEADER, fg="white",
            font=("Arial", 14, "bold"),
            pady=12,
        ).pack()

    def _build_status_panel(self) -> None:
        frame = tk.LabelFrame(
            self._root, text=" Current Status ",
            bg=self.COLOUR_PANEL, fg=self.COLOUR_HEADER,
            font=("Arial", 10, "bold"), padx=10, pady=10,
        )
        frame.pack(fill=tk.X, padx=15, pady=(15, 5))

        # Row 1 — heating state
        row1 = tk.Frame(frame, bg=self.COLOUR_PANEL)
        row1.pack(fill=tk.X, pady=3)
        tk.Label(row1, text="State:", bg=self.COLOUR_PANEL,
                 font=("Arial", 11), width=16, anchor="w").pack(side=tk.LEFT)
        self._lbl_state = tk.Label(
            row1, text="● IDLE",
            bg=self.COLOUR_PANEL, fg=self.COLOUR_IDLE,
            font=("Arial", 12, "bold"),
        )
        self._lbl_state.pack(side=tk.LEFT)

        # Row 2 — temperature
        row2 = tk.Frame(frame, bg=self.COLOUR_PANEL)
        row2.pack(fill=tk.X, pady=3)
        tk.Label(row2, text="Temperature:", bg=self.COLOUR_PANEL,
                 font=("Arial", 11), width=16, anchor="w").pack(side=tk.LEFT)
        self._lbl_temp = tk.Label(
            row2, text="18.0 °C",
            bg=self.COLOUR_PANEL, font=("Arial", 12),
        )
        self._lbl_temp.pack(side=tk.LEFT)

        # Row 3 — active slot
        row3 = tk.Frame(frame, bg=self.COLOUR_PANEL)
        row3.pack(fill=tk.X, pady=3)
        tk.Label(row3, text="Active Slot:", bg=self.COLOUR_PANEL,
                 font=("Arial", 11), width=16, anchor="w").pack(side=tk.LEFT)
        self._lbl_slot = tk.Label(
            row3, text="No active slot",
            bg=self.COLOUR_PANEL, font=("Arial", 11),
        )
        self._lbl_slot.pack(side=tk.LEFT)

    def _build_add_form(self) -> None:
        frame = tk.LabelFrame(
            self._root, text=" Add Schedule Slot ",
            bg=self.COLOUR_PANEL, fg=self.COLOUR_HEADER,
            font=("Arial", 10, "bold"), padx=10, pady=10,
        )
        frame.pack(fill=tk.X, padx=15, pady=5)

        # Input row
        input_row = tk.Frame(frame, bg=self.COLOUR_PANEL)
        input_row.pack(fill=tk.X)

        # Start time
        tk.Label(input_row, text="Start (HH:MM):",
                 bg=self.COLOUR_PANEL, font=("Arial", 10)).grid(
            row=0, column=0, padx=(0, 5), sticky="w")
        self._entry_start = tk.Entry(input_row, width=8, font=("Arial", 11))
        self._entry_start.grid(row=0, column=1, padx=(0, 15))

        # End time
        tk.Label(input_row, text="End (HH:MM):",
                 bg=self.COLOUR_PANEL, font=("Arial", 10)).grid(
            row=0, column=2, padx=(0, 5), sticky="w")
        self._entry_end = tk.Entry(input_row, width=8, font=("Arial", 11))
        self._entry_end.grid(row=0, column=3, padx=(0, 15))

        # Temperature
        tk.Label(input_row, text="Temp (°C):",
                 bg=self.COLOUR_PANEL, font=("Arial", 10)).grid(
            row=0, column=4, padx=(0, 5), sticky="w")
        self._entry_temp = tk.Entry(input_row, width=6, font=("Arial", 11))
        self._entry_temp.grid(row=0, column=5, padx=(0, 15))

        # Save button
        btn = tk.Button(
            frame, text="Save Slot",
            command=self._on_save_clicked,
            bg=self.COLOUR_HEADER, fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT, padx=10, pady=4,
            cursor="hand2",
        )
        btn.pack(pady=(10, 0))

        # Manual trigger section
        manual_frame = tk.LabelFrame(
            self._root, text=" Manual Control ",
            bg=self.COLOUR_PANEL, fg=self.COLOUR_HEADER,
            font=("Arial", 10, "bold"), padx=10, pady=10,
        )
        manual_frame.pack(fill=tk.X, padx=15, pady=5)

        tk.Label(manual_frame, text="Temp (°C):",
                 bg=self.COLOUR_PANEL, font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 5))

        self._entry_manual_temp = tk.Entry(manual_frame, width=6, font=("Arial", 11))
        self._entry_manual_temp.pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            manual_frame, text="Manual Trigger",
            command=self._on_manual_trigger_clicked,
            bg="#E67E22", fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT, padx=8, pady=4, cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            manual_frame, text="Cancel Manual",
            command=self._on_cancel_manual_clicked,
            bg="#C0392B", fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT, padx=8, pady=4, cursor="hand2",
        ).pack(side=tk.LEFT)

    def _build_slot_list(self) -> None:
        frame = tk.LabelFrame(
            self._root, text=" Saved Schedule Slots ",
            bg=self.COLOUR_PANEL, fg=self.COLOUR_HEADER,
            font=("Arial", 10, "bold"), padx=10, pady=10,
        )
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        # Treeview columns
        cols = ("ID", "Start", "End", "Temp (°C)", "Status")
        self._tree = ttk.Treeview(frame, columns=cols,
                                   show="headings", height=8)
        for col in cols:
            self._tree.heading(col, text=col)
        self._tree.column("ID", width=40, anchor="center")
        self._tree.column("Start", width=80, anchor="center")
        self._tree.column("End", width=80, anchor="center")
        self._tree.column("Temp (°C)", width=90, anchor="center")
        self._tree.column("Status", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL,
                                   command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Button row
        btn_row = tk.Frame(frame, bg=self.COLOUR_PANEL)
        btn_row.pack(fill=tk.X, pady=(8, 0))

        tk.Button(
            btn_row, text="Delete Selected",
            command=self._on_delete_clicked,
            bg="#C0392B", fg="white",
            font=("Arial", 9, "bold"),
            relief=tk.FLAT, padx=8, pady=3, cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        # Enable/Disable buttons — Iteration 3 sub-functionality
        # Stubbed here so the UI is complete; logic wired in Iteration 3
        tk.Button(
            btn_row, text="Enable",
            command=self._on_enable_clicked,
            bg="#27AE60", fg="white",
            font=("Arial", 9, "bold"),
            relief=tk.FLAT, padx=8, pady=3, cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_row, text="Disable",
            command=self._on_disable_clicked,
            bg="#E67E22", fg="white",
            font=("Arial", 9, "bold"),
            relief=tk.FLAT, padx=8, pady=3, cursor="hand2",
        ).pack(side=tk.LEFT)

    # ── Event handlers ────────────────────────────────────────────────

    def _on_save_clicked(self) -> None:
        """
        Handle Save Slot button click.
        Traceability: SE-F-01, SE-F-02, SE-F-03
        """
        start = self._entry_start.get()
        end = self._entry_end.get()
        temp = self._entry_temp.get()

        success, error = self._manager.add_slot(start, end, temp)

        if not success:
            # SE-F-03 — show validation error
            messagebox.showerror("Invalid Input", error)
            return

        # Clear form fields
        self._entry_start.delete(0, tk.END)
        self._entry_end.delete(0, tk.END)
        self._entry_temp.delete(0, tk.END)

        self._refresh_slot_list()
        messagebox.showinfo("Saved", "Schedule slot saved successfully.")

    def _on_manual_trigger_clicked(self) -> None:
        """
        Handle Manual Trigger button click.
        Traceability: MT-F-01
        """
        temp_str = self._entry_manual_temp.get()
        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Invalid Input", "Enter a valid temperature.")
            return

        self._controller.manual_trigger(temp)
        messagebox.showinfo("Manual Mode", f"Manual heating started at {temp}°C")

    def _on_cancel_manual_clicked(self) -> None:
        """
        Handle Cancel Manual button click.
        Traceability: MT-F-02
        """
        self._controller.cancel_manual()
        messagebox.showinfo("Manual Mode Cancelled", "Schedule will resume automatically.")

    def _on_delete_clicked(self) -> None:
        """Handle Delete Selected button click."""
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a slot.")
            return
        slot_id = int(self._tree.item(selected[0], "values")[0])
        self._manager.remove_slot(slot_id)
        self._refresh_slot_list()

    def _on_enable_clicked(self) -> None:
        """
        Handle Enable button click.
        Traceability: DE-F-02
        Stub in Iteration 1 — fully wired in Iteration 3.
        """
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a slot.")
            return
        slot_id = int(self._tree.item(selected[0], "values")[0])
        self._manager.enable_slot(slot_id)
        self._refresh_slot_list()

    def _on_disable_clicked(self) -> None:
        """
        Handle Disable button click.
        Traceability: DE-F-01
        Stub in Iteration 1 — fully wired in Iteration 3.
        """
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a slot.")
            return
        slot_id = int(self._tree.item(selected[0], "values")[0])
        self._manager.disable_slot(slot_id)
        self._refresh_slot_list()

    # ── Helpers ───────────────────────────────────────────────────────

    def _refresh_slot_list(self) -> None:
        """Clear and repopulate the schedule list treeview."""
        for row in self._tree.get_children():
            self._tree.delete(row)
        for slot in self._manager.get_all_slots():
            status = "Enabled" if slot.enabled else "Disabled"
            self._tree.insert("", tk.END, values=(
                slot.slot_id,
                slot.start_time.strftime("%H:%M"),
                slot.end_time.strftime("%H:%M"),
                f"{slot.temperature:.1f}",
                status,
            ))

    def show_status(self) -> None:
        """
        Public method to trigger a manual display refresh.
        Traceability: SD-F-01
        """
        status = self._controller._thermostat.get_status()
        self._update_status_panel(
            is_heating=status["is_heating"],
            temperature=status["current_temperature"],
            active_slot=self._controller.get_active_slot(),
        )
