from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.db.models import Avg, Min, Max
import json

from .models import Paddock, PastureMeasurement
from .forms import PastureMeasurementForm, PaddockForm, RegistrationForm
from django.contrib.auth.decorators import login_required

# =========================================================
# 1. DASHBOARD
# =========================================================
@login_required
def dashboard(request):

    total_paddocks = Paddock.objects.count()

    total_measurements = PastureMeasurement.objects.count()

    followup_count = 0
    paddocks = Paddock.objects.all()

    chart_labels = []
    chart_averages = []
    chart_colors = []

    color_palette = [
        "#22c55e", "#3b82f6", "#f59e0b", "#ef4444",
        "#8b5cf6", "#06b6d4", "#ec4899", "#14b8a6",
    ]

    for paddock in paddocks:
        measurements = PastureMeasurement.objects.filter(paddock=paddock)
        count = measurements.count()
        if count == 0:
            followup_count += 1
            chart_labels.append(paddock.paddock_name)
            chart_averages.append(0)
            chart_colors.append("#d1d5db")
        else:
            avg = measurements.aggregate(avg=Avg("pasture_cover"))["avg"]
            if avg < 1800:
                followup_count += 1
            chart_labels.append(paddock.paddock_name)
            chart_averages.append(float(avg))
            chart_colors.append(color_palette[len(chart_labels) % len(color_palette)])

    chart_data = json.dumps({
        "labels": chart_labels,
        "values": chart_averages,
        "colors": chart_colors,
    })

    context = {
        "total_paddocks": total_paddocks,
        "total_measurements": total_measurements,
        "followup_count": followup_count,
        "chart_data": chart_data,
    }

    return render(
        request,
        "pasture/dashboard.html",
        context
    )


# =========================================================
# 2. LIST ALL PADDOCKS
# =========================================================
@login_required
def paddock_list(request):

    paddocks = Paddock.objects.all().order_by("paddock_id")

    context = {
        "paddocks": paddocks
    }

    return render(
        request,
        "pasture/paddock_list.html",
        context
    )


# =========================================================
# 3. DISPLAY ONE PADDOCK + ITS HISTORY
# =========================================================
@login_required
def paddock_detail(request, paddock_id):

    paddock = get_object_or_404(
        Paddock,
        paddock_id=paddock_id
    )

    measurements = PastureMeasurement.objects.filter(
        paddock=paddock
    ).order_by("-measurement_date")

    count = measurements.count()

    summary = {
        "count": count,
        "average": None,
        "minimum": None,
        "maximum": None,
    }

    chart_labels = []
    chart_values = []

    if count > 0:

        agg = measurements.aggregate(
            average=Avg("pasture_cover"),
            minimum=Min("pasture_cover"),
            maximum=Max("pasture_cover"),
        )

        summary["average"] = agg["average"]
        summary["minimum"] = agg["minimum"]
        summary["maximum"] = agg["maximum"]

        for m in measurements.order_by("measurement_date"):
            chart_labels.append(m.measurement_date.strftime("%d/%m/%Y"))
            chart_values.append(float(m.pasture_cover))

    chart_data = json.dumps({
        "labels": chart_labels,
        "values": chart_values,
    })

    context = {
        "paddock": paddock,
        "measurements": measurements,
        "summary": summary,
        "chart_data": chart_data,
    }

    return render(
        request,
        "pasture/paddock_detail.html",
        context
    )


# =========================================================
# 4. ADD PASTURE MEASUREMENT
# =========================================================
@login_required
def add_measurement(request):

    if request.method == "POST":

        form = PastureMeasurementForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect("measurement_list")

    else:

        form = PastureMeasurementForm()

    context = {
        "form": form
    }

    return render(
        request,
        "pasture/measurement_form.html",
        context
    )


# =========================================================
# 5. DISPLAY ALL MEASUREMENTS
# =========================================================
@login_required
def measurement_list(request):

    paddocks = Paddock.objects.all().order_by("paddock_id")

    grouped = []

    for paddock in paddocks:

        measurements = PastureMeasurement.objects.filter(
            paddock=paddock
        ).order_by("-measurement_date")

        count = measurements.count()

        if count == 0:
            continue

        summary = measurements.aggregate(
            average=Avg("pasture_cover"),
        )

        grouped.append({
            "paddock": paddock,
            "measurements": measurements,
            "count": count,
            "average": summary["average"],
        })

    context = {
        "grouped": grouped
    }

    return render(
        request,
        "pasture/measurement_list.html",
        context
    )


# =========================================================
# 6. REPORT
# =========================================================
@login_required
def report(request):

    paddocks = Paddock.objects.all().order_by("paddock_id")

    reports = []

    chart_labels = []
    chart_averages = []
    chart_minimums = []
    chart_maximums = []
    chart_border_colors = []

    color_palette = [
        "#22c55e", "#3b82f6", "#f59e0b", "#ef4444",
        "#8b5cf6", "#06b6d4", "#ec4899", "#14b8a6",
    ]

    for paddock in paddocks:

        measurements = PastureMeasurement.objects.filter(
            paddock=paddock
        )

        count = measurements.count()

        if count == 0:

            reports.append({
                "paddock": paddock,
                "count": 0,
                "average": None,
                "minimum": None,
                "maximum": None,
                "status": "NO MEASUREMENTS",
                "follow_up": True,
                "reason": "No measurements",
            })

            chart_labels.append(paddock.paddock_name)
            chart_averages.append(0)
            chart_minimums.append(0)
            chart_maximums.append(0)
            chart_border_colors.append("#d1d5db")

            continue

        summary = measurements.aggregate(
            average=Avg("pasture_cover"),
            minimum=Min("pasture_cover"),
            maximum=Max("pasture_cover"),
        )

        average = summary["average"]
        minimum = summary["minimum"]
        maximum = summary["maximum"]

        if average < 1800:

            status = "LOW"
            follow_up = True
            reason = "Low pasture"

        else:

            status = "OK"
            follow_up = False
            reason = None

        reports.append({
            "paddock": paddock,
            "count": count,
            "average": average,
            "minimum": minimum,
            "maximum": maximum,
            "status": status,
            "follow_up": follow_up,
            "reason": reason,
        })

        chart_labels.append(paddock.paddock_name)
        chart_averages.append(float(average))
        chart_minimums.append(float(minimum))
        chart_maximums.append(float(maximum))
        chart_border_colors.append(
            color_palette[len(chart_labels) % len(color_palette)]
        )

    chart_data = json.dumps({
        "labels": chart_labels,
        "averages": chart_averages,
        "minimums": chart_minimums,
        "maximums": chart_maximums,
        "colors": chart_border_colors,
    })

    context = {
        "reports": reports,
        "chart_data": chart_data,
    }

    return render(
        request,
        "pasture/report.html",
        context
    )
    

@login_required
def add_paddock(request):
    if request.method == "POST":
        form = PaddockForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Paddock added successfully.")
            return redirect("paddock_list")

    else:
        form = PaddockForm()

    return render(request, "pasture/add_paddock.html", {
        "form": form
    })


# =========================================================
# 8. EDIT PADDOCK
# =========================================================
@login_required
def edit_paddock(request, paddock_id):

    paddock = get_object_or_404(Paddock, paddock_id=paddock_id)

    if request.method == "POST":

        form = PaddockForm(request.POST, instance=paddock)

        if form.is_valid():
            form.save()
            messages.success(request, "Paddock updated successfully.")
            return redirect("paddock_detail", paddock_id=paddock.paddock_id)

    else:

        form = PaddockForm(instance=paddock)

    return render(request, "pasture/edit_paddock.html", {
        "form": form,
        "paddock": paddock,
    })


# =========================================================
# 9. DELETE PADDOCK
# =========================================================
@login_required
def delete_paddock(request, paddock_id):

    paddock = get_object_or_404(Paddock, paddock_id=paddock_id)

    if request.method == "POST":

        paddock_name = paddock.paddock_name
        paddock.delete()
        messages.success(request, f"Paddock \"{paddock_name}\" deleted successfully.")
        return redirect("paddock_list")

    return render(request, "pasture/delete_paddock.html", {
        "paddock": paddock,
    })


# =========================================================
# 10. EDIT MEASUREMENT
# =========================================================
@login_required
def edit_measurement(request, pk):

    measurement = get_object_or_404(PastureMeasurement, pk=pk)

    if request.method == "POST":

        form = PastureMeasurementForm(request.POST, instance=measurement)

        if form.is_valid():
            form.save()
            messages.success(request, "Measurement updated successfully.")
            return redirect("paddock_detail", paddock_id=measurement.paddock.paddock_id)

    else:

        form = PastureMeasurementForm(instance=measurement)

    return render(request, "pasture/edit_measurement.html", {
        "form": form,
        "measurement": measurement,
    })


# =========================================================
# 11. DELETE MEASUREMENT
# =========================================================
@login_required
def delete_measurement(request, pk):

    measurement = get_object_or_404(PastureMeasurement, pk=pk)

    if request.method == "POST":

        paddock_id = measurement.paddock.paddock_id
        measurement.delete()
        messages.success(request, "Measurement deleted successfully.")
        return redirect("paddock_detail", paddock_id=paddock_id)

    return render(request, "pasture/delete_measurement.html", {
        "measurement": measurement,
    })


# =========================================================
# 12. REGISTER
# =========================================================
def register(request):

    if request.method == "POST":

        form = RegistrationForm(request.POST)

        if form.is_valid():

            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect("dashboard")

    else:

        form = RegistrationForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "registration/registration.html",
        context,
    )