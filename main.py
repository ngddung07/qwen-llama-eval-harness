"""Fill in the stage interfaces in your own workspace."""
import math

def validate(records):
    validated = []
    errors = []
    stats = ["id", "answer", "confidence", "latency_ms"]
    id_track = {}
    for idx, record in enumerate(records):
        if any(stat not in record for stat in stats):
            for stat in stats:
                if stat not in record:
                    errors.append(f"record {idx} {stat} not found")
        else:
            record_id, answer, confidence, latency_ms = record["id"], record["answer"], record["confidence"], record["latency_ms"] 
            if type(record_id) is not str: 
                errors.append(f"dtype of record {idx} id not str")
                continue
            elif len(record_id) == 0:
                errors.append(f"record {idx} id is empty string")
                continue
            elif record_id in id_track:
                errors.append(f"record {idx} id used by record {id_track[record_id]}")
                continue
            id_track[record_id] = idx
            if type(answer) is not str:
                errors.append(f"dtype of record {idx} answer not str")
                continue
            if type(confidence) is not float and type(confidence) is not int: 
                errors.append(f"dtype of record {idx} confidence not float or int")
                continue
            elif not math.isfinite(confidence):
                errors.append(f"record {idx} confidence not finite")
                continue
            elif confidence > 1:
                errors.append(f"record {idx} confidence > 1")
                continue
            elif confidence < 0:
                errors.append(f"record {idx} confidence < 0")
                continue
            if type(latency_ms) is not float and type(latency_ms) is not int:
                errors.append(f"dtype of record {idx} latency_ms not float or int")
                continue
            elif not math.isfinite(latency_ms):
                errors.append(f"record {idx} latency_ms not finite")
                continue
            elif latency_ms < 0:
                errors.append(f"record {idx} latency_ms < 0")
                continue
            validated.append(record)
    if len(errors) > 0:
        raise ValueError("\n".join(errors)) 
    else: 
        return validated


def correct(record, labels):
    label, answer = labels[record["id"]], record["answer"]
    return " ".join(label.lower().split()) == " ".join(answer.lower().split())

def accuracy(records, labels):
    try:
        validate(records)
    except ValueError as exc:
        raise exc
    else:
        accurate = 0
        valid = 0
        errors = []
        total = len(labels)
        for idx, record in enumerate(records):
            if record["id"] not in labels:
                errors.append(f"record {idx} id has no labels")
                continue
            valid += 1
            accurate += int(correct(record, labels))
        accuracy = accurate / total if total > 0 else 0.0
        coverage = valid / total if total > 0 else 0.0
        if len(errors) > 0:
            raise ValueError("\n".join(errors))
        return {"correct": accurate, "total": total, "accuracy": accuracy, "coverage": coverage}


def calibration(records, labels, bins=5):
    if type(bins) is not int or bins <= 0:
        raise ValueError("bin count not a positive integer")
    try:
        validate(records)
    except ValueError as exc:
        raise exc
    else:
        bin_stats = [{"count": 0, "confidence": 0, "accuracy": 0} for i in range(bins)]
        errors = []
        for idx, record in enumerate(records):
            if record["id"] not in labels:
                errors.append(f"record {idx} id has no labels")
                continue
            confidence = record["confidence"]
            b = min(math.floor(confidence * bins), bins-1)
            bin_stats[b]["count"] += 1
            count = bin_stats[b]["count"]
            bin_stats[b]["confidence"] = (count-1)/count * bin_stats[b]["confidence"] + 1/count * confidence
            correct_answer = int(correct(record, labels))
            bin_stats[b]["accuracy"] = (count-1)/count * bin_stats[b]["accuracy"] + 1/count * correct_answer
        ece = 0
        count = 0
        output_bins = []
        for i, bin in enumerate(bin_stats):
            if bin["count"] > 0:
                bin["bin"] = i
                bin["gap"] = abs(bin["accuracy"] - bin["confidence"])
                count += bin["count"]
                ece += bin["count"] * bin["gap"]
                output_bins.append(bin)
        ece = ece / count if count > 0 else 0
        if len(errors) > 0:
            raise ValueError("\n".join(errors))
        return {"ece": ece, "bins": output_bins}


def percentile(values, p):
    if (type(p) is not float and type(p) is not int) or not math.isfinite(p) or p <= 0 or p > 1:
        raise ValueError("percentage not a finite number between 0 (exclusive) and 1 (inclusive)")
    for value in values:  
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{value} not a non-negative finite number")
    N = len(values)
    if N == 0:
        return None
    return sorted(values)[math.ceil(p * N) - 1]
    

def scorecard(records, labels, source):
    if type(source) is not str or len(source.split()) == 0:
        raise ValueError("source is not a non-empty string (excluding whitespace)")
    output = accuracy(records, labels)
    output["calibration"] = calibration(records, labels)
    values = [record["latency_ms"] for record in records]
    output["p50_ms"], output["p95_ms"] = percentile(values, 0.5), percentile(values, 0.95)
    output["measured_predictions"] = len(records)
    output["source"] = source
    return output
