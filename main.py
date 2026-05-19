import csv
import numpy as np
from scipy.signal import find_peaks
from kivy.app import App
from kivy_garden.mapview import MapMarker, MapView
from kivy.clock import Clock
from lineMapLayer import LineMapLayer


class FileDatasource:
    def __init__(self, accel_path, gps_path):
        self.accel_data = []
        self.gps_data = []
        self._read_accel(accel_path)
        self._read_gps(gps_path)

    def _read_accel(self, path):
        with open(path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    self.accel_data.append({
                        "x": int(row["X"]),
                        "y": int(row["Y"]),
                        "z": int(row["Z"]),
                    })
                except (ValueError, TypeError):
                    pass

    def _read_gps(self, path):
        with open(path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.gps_data.append([
                    float(row["latitude"]),
                    float(row["longitude"]),
                ])


class MapViewApp(App):
    def __init__(self, **kwargs):
        super().__init__()
        self.datasource = FileDatasource("data.csv", "gps.csv")
        self.car_marker = None
        self.current_index = 0
        self.line_layer = LineMapLayer(color=[0, 0, 1, 1], width=3)
        self.potholes = []
        self.bumps = []
        self.analyze_road()

    def analyze_road(self):
        z_values = np.array([d["z"] for d in self.datasource.accel_data])
        gps = self.datasource.gps_data
        num_gps = len(gps)
        chunk_size = max(1, len(z_values) // num_gps)

        # find bumps (maxima) and potholes (minima) per chunk
        for i in range(num_gps):
            start = i * chunk_size
            end = min(start + chunk_size, len(z_values))
            chunk = z_values[start:end]
            if len(chunk) < 3:
                continue

            # bumps: peaks above threshold
            peaks, _ = find_peaks(chunk, height=17000, distance=5, prominence=500)
            if len(peaks) > 0:
                self.bumps.append(gps[i])

            # potholes: invert and find peaks (= minima in original)
            inverted = -chunk
            valleys, _ = find_peaks(inverted, height=-15000, distance=5, prominence=500)
            if len(valleys) > 0:
                self.potholes.append(gps[i])

    def on_start(self):
        gps = self.datasource.gps_data
        if not gps:
            return

        self.mapview.add_layer(self.line_layer, mode="scatter")

        self.car_marker = MapMarker(lat=gps[0][0], lon=gps[0][1], source="images/car.png")
        self.mapview.add_marker(self.car_marker)

        for point in self.potholes:
            self.set_pothole_marker(point)

        for point in self.bumps:
            self.set_bump_marker(point)

        Clock.schedule_interval(self.update, 1)

    def update(self, *args):
        gps = self.datasource.gps_data
        if self.current_index >= len(gps):
            return False

        point = gps[self.current_index]
        self.update_car_marker(point)
        self.line_layer.add_point(point)
        self.current_index += 1

    def check_road_quality(self):
        # analysis is done in analyze_road() at init
        pass

    def update_car_marker(self, point):
        self.mapview.remove_marker(self.car_marker)
        self.car_marker = MapMarker(lat=point[0], lon=point[1], source="images/car.png")
        self.mapview.add_marker(self.car_marker)

    def set_pothole_marker(self, point):
        marker = MapMarker(
            lat=point[0],
            lon=point[1],
            source="images/pothole.png",
        )
        self.mapview.add_marker(marker)

    def set_bump_marker(self, point):
        marker = MapMarker(
            lat=point[0],
            lon=point[1],
            source="images/bump.png",
        )
        self.mapview.add_marker(marker)

    def build(self):
        gps = self.datasource.gps_data
        if gps:
            lat, lon = gps[0]
        else:
            lat, lon = 50.45, 30.52
        self.mapview = MapView(zoom=14, lat=lat, lon=lon)
        return self.mapview


if __name__ == "__main__":
    MapViewApp().run()
