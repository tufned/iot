from csv import reader
from datetime import datetime
from domain.accelerometer import Accelerometer
from domain.gps import Gps
from domain.aggregated_data import AggregatedData
from domain.parking import Parking


class CsvReader:
    def __init__(self, filename: str):
        self.filename = filename
        self.file = None
        self.reader = None

    def open(self):
        self.file = open(self.filename, "r")
        self.reader = reader(self.file)
        next(self.reader, None)

    def close(self):
        if self.file:
            self.file.close()

    def next(self):
        try:
            return next(self.reader)
        except StopIteration:
            self.close()
            self.open()
            return next(self.reader)


class FileDatasource:
    def __init__(
        self,
        accelerometer_filename: str,
        gps_filename: str,
        parking_filename: str,
    ) -> None:
        self.accel = CsvReader(accelerometer_filename)
        self.gps = CsvReader(gps_filename)
        self.parking = CsvReader(parking_filename)

    def read(self) -> AggregatedData:
        accel_row = self.accel.next()
        gps_row = self.gps.next()
        return AggregatedData(
            accelerometer=Accelerometer(int(accel_row[0]), int(accel_row[1]), int(accel_row[2])),
            gps=Gps(float(gps_row[0]), float(gps_row[1])),
            time=datetime.now(),
        )

    def read_parking(self) -> Parking:
        row = self.parking.next()
        return Parking(
            empty_count=int(row[0]),
            gps=Gps(float(row[1]), float(row[2])),
        )

    def startReading(self):
        self.accel.open()
        self.gps.open()
        self.parking.open()

    def stopReading(self):
        self.accel.close()
        self.gps.close()
        self.parking.close()
