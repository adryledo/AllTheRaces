from dataclasses import dataclass
import difflib

@dataclass
class Region:
    regionId: str
    name: str
    country: str
    
    _regions_by_country = {
        'ES': [
            ("ES-1", "A Coruna"),
            ("ES-2", "Alava"),
            ("ES-3", "Albacete"),
            ("ES-4", "Alicante"),
            ("ES-5", "Almeria"),
            ("ES-6", "Asturias"),
            ("ES-7", "Avila"),
            ("ES-8", "Badajoz"),
            ("ES-9", "Barcelona"),
            ("ES-10", "Burgos"),
            ("ES-11", "Caceres"),
            ("ES-12", "Cadiz"),
            ("ES-13", "Cantabria"),
            ("ES-14", "Castellon"),
            ("ES-15", "Ceuta"),
            ("ES-16", "Ciudad Real"),
            ("ES-17", "Cordoba"),
            ("ES-18", "Cuenca"),
            ("ES-19", "Girona"),
            ("ES-20", "Granada"),
            ("ES-21", "Guadalajara"),
            ("ES-22", "Guipuzcoa"),
            ("ES-23", "Huelva"),
            ("ES-24", "Huesca"),
            ("ES-25", "Illes Balears"),
            ("ES-26", "Jaen"),
            ("ES-27", "La Rioja"),
            ("ES-28", "Las Palmas"),
            ("ES-29", "Leon"),
            ("ES-30", "Lleida"),
            ("ES-31", "Lugo"),
            ("ES-32", "Madrid"),
            ("ES-33", "Malaga"),
            ("ES-34", "Melilla"),
            ("ES-35", "Murcia"),
            ("ES-36", "Navarra"),
            ("ES-37", "Ourense"),
            ("ES-38", "Palencia"),
            ("ES-39", "Pontevedra"),
            ("ES-40", "Salamanca"),
            ("ES-41", "Santa Cruz De Tenerife"),
            ("ES-42", "Segovia"),
            ("ES-43", "Sevilla"),
            ("ES-44", "Soria"),
            ("ES-45", "Tarragona"),
            ("ES-46", "Teruel"),
            ("ES-47", "Toledo"),
            ("ES-48", "Valencia"),
            ("ES-49", "Valladolid"),
            ("ES-50", "Vizcaya"),
            ("ES-51", "Zamora"),
            ("ES-52", "Zaragoza")
        ]
    }

    def __init__(self, name: str, country: str = 'ES'):
        region_tuple = None
        for rid, rname in Region._regions_by_country.get(country, []):
            if rname == name or rid == name:
                region_tuple = (rid, rname)
                break
        if not region_tuple:
            raise ValueError(f"Region '{name}' not valid for country '{country}'.")
        self.regionId = region_tuple[0]
        self.name = region_tuple[1]
        self.country = country

    @classmethod
    def all(cls, country: str = 'ES'):
        return [cls(rname, country) for rid, rname in cls._regions_by_country.get(country, [])]

    @classmethod
    def from_id(cls, regionId: str, country: str = 'ES'):
        for rid, rname in cls._regions_by_country.get(country, []):
            if rid == regionId:
                return cls(rname, country)
        raise ValueError(f"RegionId '{regionId}' not valid for country '{country}'.")
    
    @classmethod
    def from_similar_name(cls, name: str, country: str = 'ES'):
        name_norm = name.lower().replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
        # 1. Exact match (case-insensitive, accent-insensitive)
        for rid, rname in cls._regions_by_country.get(country, []):
            rname_norm = rname.lower().replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
            if rname_norm == name_norm:
                return cls(rname, country)
        # 2. Startswith (case-insensitive, accent-insensitive)
        for rid, rname in cls._regions_by_country.get(country, []):
            rname_norm = rname.lower().replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
            if rname_norm.startswith(name_norm) or name_norm.startswith(rname_norm):
                return cls(rname, country)
        # 3. Similarity (case-insensitive, accent-insensitive, min 5 chars, similarity > 0.85)
        best_match = None
        best_score = 0.0
        for rid, rname in cls._regions_by_country.get(country, []):
            rname_norm = rname.lower().replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
            if len(name_norm) >= 5 and len(rname_norm) >= 5:
                similarity = difflib.SequenceMatcher(None, rname_norm, name_norm).ratio()
                if similarity > 0.85 and similarity > best_score:
                    best_match = rname
                    best_score = similarity
        if best_match:
            return cls(best_match, country)
        return None

    def __eq__(self, other):
        return isinstance(other, Region) and self.regionId == other.regionId and self.country == other.country

    def __hash__(self):
        return hash((self.regionId, self.country))

    def __repr__(self):
        return f"Region(regionId='{self.regionId}', name='{self.name}', country='{self.country}')"
