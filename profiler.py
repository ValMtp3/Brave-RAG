import time
from typing import Dict, List, Callable, Any
from contextlib import contextmanager


class RAGProfiler:
    def __init__(self):
        self.timings: Dict[str, List[float]] = {}
        self.current_step = None
        self.step_start = None

    @contextmanager
    def profile_step(self, step_name: str):
        """Context manager pour chronométrer une étape."""
        start = time.perf_counter()
        try:
            yield
        finally:
            duration = time.perf_counter() - start
            if step_name not in self.timings:
                self.timings[step_name] = []
            self.timings[step_name].append(duration)

    def get_stats(self) -> Dict[str, Dict[str, float]]:
        """Retourne les statistiques de temps pour chaque étape."""
        stats = {}
        for step, times in self.timings.items():
            if times:
                stats[step] = {
                    "total": sum(times),
                    "count": len(times),
                    "avg": sum(times) / len(times),
                    "min": min(times),
                    "max": max(times),
                }
        return stats

    def print_report(self):
        """Affiche un rapport détaillé des performances."""
        stats = self.get_stats()

        if not stats:
            print("Aucune donnée de profiling collectée.")
            return

        print("\n" + "=" * 80)
        print("📊 RAPPORT DE PERFORMANCE RAG")
        print("=" * 80)

        total_time = sum(s["total"] for s in stats.values())

        sorted_steps = sorted(stats.items(), key=lambda x: x[1]["total"], reverse=True)

        for step, data in sorted_steps:
            percentage = (data["total"] / total_time * 100) if total_time > 0 else 0
            print(f"\n🔹 {step}")
            print(f"   Temps total:  {data['total']:.3f}s ({percentage:.1f}%)")
            print(f"   Occurrences:  {data['count']}")
            if data["count"] > 1:
                print(f"   Moyenne:      {data['avg']:.3f}s")
                print(f"   Min/Max:      {data['min']:.3f}s / {data['max']:.3f}s")

        print("\n" + "-" * 80)
        print(f"⏱️  TEMPS TOTAL: {total_time:.3f}s")
        print("=" * 80 + "\n")

    def reset(self):
        """Réinitialise toutes les données de profiling."""
        self.timings.clear()
