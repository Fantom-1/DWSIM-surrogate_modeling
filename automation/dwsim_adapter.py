"""
DWSIM Automation Adapter

Purpose
-------
Centralized interface between DWSIM and the ML dataset-generation
pipeline.

Design principles
-----------------
1. DWSIM is the simulation source of truth.
2. Raw API values are preserved before conversion.
3. Unit conversion is explicit and centralized.
4. No dataset-generation logic is placed inside this adapter.
5. Read methods are separated from future write/calculation methods.
6. DWSIM-specific Python.NET reflection is isolated here.

Current scope
-------------
READ ONLY.

No flowsheet calculation or modification is performed by this module.
"""

import os
import sys
from pathlib import Path


class DWSIMAdapter:

    def __init__(self, dwsim_dir=None):

        dwsim_dir = (
            dwsim_dir
            if dwsim_dir is not None
            else os.environ.get("DWSIM_DIR")
        )

        if not dwsim_dir:
            raise RuntimeError(
                "DWSIM_DIR environment variable is not set."
            )

        self.dwsim_dir = (
            Path(dwsim_dir)
            .expanduser()
            .resolve()
        )

        if not self.dwsim_dir.exists():
            raise RuntimeError(
                f"DWSIM directory does not exist:\n"
                f"{self.dwsim_dir}"
            )

        self._configure_paths()

        import clr

        clr.AddReference("DWSIM.Automation")

        from DWSIM.Automation import Automation3

        self.automation = Automation3()
        self.flowsheet = None


    # ================================================================
    # Runtime configuration
    # ================================================================

    def _configure_paths(self):

        directories = [
            self.dwsim_dir,
            self.dwsim_dir / "ThermoCS",
        ]

        for directory in directories:

            if not directory.exists():
                raise RuntimeError(
                    f"Required DWSIM directory does not exist:\n"
                    f"{directory}"
                )

            directory_string = str(directory)

            if directory_string not in sys.path:
                sys.path.insert(
                    0,
                    directory_string
                )

        current_path = os.environ.get(
            "PATH",
            ""
        )

        path_entries = (
            current_path.split(os.pathsep)
            if current_path
            else []
        )

        for directory in directories:

            directory_string = str(directory)

            if directory_string not in path_entries:
                path_entries.insert(
                    0,
                    directory_string
                )

        os.environ["PATH"] = os.pathsep.join(
            path_entries
        )


    # ================================================================
    # Flowsheet
    # ================================================================

    def load_flowsheet(self, flowsheet_path):

        flowsheet_path = (
            Path(flowsheet_path)
            .expanduser()
            .resolve()
        )

        if not flowsheet_path.exists():
            raise FileNotFoundError(
                f"Flowsheet not found:\n"
                f"{flowsheet_path}"
            )

        self.flowsheet = (
            self.automation.LoadFlowsheet(
                str(flowsheet_path)
            )
        )

        return self.flowsheet


    def get_object(self, tag):

        if self.flowsheet is None:
            raise RuntimeError(
                "No flowsheet is loaded."
            )

        obj = (
            self.flowsheet
            .GetFlowsheetSimulationObject(tag)
        )

        if obj is None:
            raise KeyError(
                f"DWSIM object not found: {tag}"
            )

        return obj


    # ================================================================
    # Concrete CLR method invocation
    # ================================================================

    def invoke_method(self, obj, method_name, *args):

        runtime_type = obj.GetType()

        methods = [
            method
            for method in runtime_type.GetMethods()
            if method.Name == method_name
        ]

        if not methods:
            raise AttributeError(
                f"Method '{method_name}' was not found on "
                f"{runtime_type.FullName}"
            )

        compatible = [
            method
            for method in methods
            if len(method.GetParameters()) == len(args)
        ]

        if len(compatible) == 1:

            method = compatible[0]

        elif len(compatible) == 0:

            raise TypeError(
                f"No overload of '{method_name}' accepts "
                f"{len(args)} argument(s)."
            )

        else:

            raise TypeError(
                f"Multiple compatible overloads found for "
                f"'{method_name}'."
            )

        return method.Invoke(
            obj,
            list(args) if args else None
        )
    def set_bottoms_flow_kmol_h(
        self,
        value_kmol_h,
        column_tag="Column",
    ):
        """
        Set the distillation-column bottoms
        product molar-flow specification.

        Input:
            value_kmol_h : kmol/h

        DWSIM specification:
            Product Molar Flow Rate
            mol/s

        This method modifies the in-memory flowsheet only.
        It does NOT calculate or save the flowsheet.
        """

        column = self.get_object(column_tag)

        value_mol_s = (
            float(value_kmol_h) / 3.6
        )

        self.invoke_method(
            column,
            "SetReboilerSpec",
            "Product_Molar_Flow_Rate",
            value_mol_s,
            "mol/s",
            "",
        )

    # ================================================================
    # Flowsheet calculation
    # ================================================================

    def calculate_flowsheet(self):
        """
        Calculate the currently loaded flowsheet and wait for the
        calculation request to complete.

        This method intentionally does NOT save the flowsheet.

        Returns
        -------
        bool
            DWSIM's current Solved state.
        """

        if self.flowsheet is None:
            raise RuntimeError(
                "No flowsheet is loaded."
            )

        flowsheet_type = self.flowsheet.GetType()

        # Prefer the explicit synchronous calculation method.
        for method_name in [
            "RequestCalculationAndWait",
            "SolveFlowsheet",
        ]:

            methods = [
                method
                for method in flowsheet_type.GetMethods()
                if method.Name == method_name
                and len(method.GetParameters()) == 0
            ]

            if len(methods) == 1:

                methods[0].Invoke(
                    self.flowsheet,
                    None
                )

                solved_property = (
                    flowsheet_type.GetProperty(
                        "Solved"
                    )
                )

                if solved_property is None:
                    raise RuntimeError(
                        "DWSIM Flowsheet.Solved property "
                        "was not found."
                    )

                return bool(
                    solved_property.GetValue(
                        self.flowsheet,
                        None
                    )
                )

        raise RuntimeError(
            "Could not find a zero-argument synchronous "
            "DWSIM calculation method."
        )


    def is_flowsheet_solved(self):

        if self.flowsheet is None:
            raise RuntimeError(
                "No flowsheet is loaded."
            )

        prop = (
            self.flowsheet
            .GetType()
            .GetProperty("Solved")
        )

        if prop is None:
            raise RuntimeError(
                "DWSIM Flowsheet.Solved property "
                "was not found."
            )

        return bool(
            prop.GetValue(
                self.flowsheet,
                None
            )
        )

    # ================================================================
    # Generic read helpers
    # ================================================================

    def read_method(self, tag, method_name, *args):

        obj = self.get_object(tag)

        return self.invoke_method(
            obj,
            method_name,
            *args
        )


    # ================================================================
    # MaterialStream raw API reads
    # ================================================================

    def read_temperature_raw(self, tag):

        return self.read_method(
            tag,
            "GetTemperature"
        )


    def read_pressure_raw(self, tag):

        return self.read_method(
            tag,
            "GetPressure"
        )


    def read_molar_flow_raw(self, tag):

        return self.read_method(
            tag,
            "GetMolarFlow"
        )


    def read_mass_flow_raw(self, tag):

        return self.read_method(
            tag,
            "GetMassFlow"
        )


    def read_overall_composition_raw(self, tag):

        return self.read_method(
            tag,
            "GetOverallComposition"
        )


    def read_mass_enthalpy_raw(self, tag):

        return self.read_method(
            tag,
            "GetMassEnthalpy"
        )


    def read_mass_entropy_raw(self, tag):

        return self.read_method(
            tag,
            "GetMassEntropy"
        )


    def read_energy_flow_raw(self, tag):

        return self.read_method(
            tag,
            "GetEnergyFlow"
        )


    def read_present_phases_raw(self, tag):

        return self.read_method(
            tag,
            "GetPresentPhases"
        )


    # ================================================================
    # Unit conversions
    #
    # IMPORTANT:
    # Raw API values are never overwritten.
    # ================================================================

    @staticmethod
    def kelvin_to_celsius(value):

        return value - 273.15


    @staticmethod
    def pascal_to_bar(value):

        return value / 100000.0


    @staticmethod
    def mol_s_to_kmol_h(value):

        return value * 3.6


    @staticmethod
    def j_kg_to_kj_kg(value):

        return value / 1000.0


    # ================================================================
    # Convenience stream-state reader
    # ================================================================

    def read_material_stream_state(self, tag):

        """
        Read all currently approved MaterialStream state variables.

        Returns a dictionary containing BOTH:
            raw DWSIM API values
            converted dataset/report values

        No calculation is performed.
        """

        temperature_raw = (
            self.read_temperature_raw(tag)
        )

        pressure_raw = (
            self.read_pressure_raw(tag)
        )

        molar_flow_raw = (
            self.read_molar_flow_raw(tag)
        )

        mass_flow_raw = (
            self.read_mass_flow_raw(tag)
        )

        composition_raw = (
            self.read_overall_composition_raw(tag)
        )

        enthalpy_raw = (
            self.read_mass_enthalpy_raw(tag)
        )

        entropy_raw = (
            self.read_mass_entropy_raw(tag)
        )

        energy_flow_raw = (
            self.read_energy_flow_raw(tag)
        )

        

        return {

            "raw": {
                "temperature_K": temperature_raw,
                "pressure_Pa": pressure_raw,
                "molar_flow_mol_s": molar_flow_raw,
                "mass_flow_kg_s": mass_flow_raw,
                "overall_molar_composition": list(
                    composition_raw
                ),
                "mass_enthalpy_J_kg": enthalpy_raw,
                "mass_entropy_J_kg_K": entropy_raw,
                "energy_flow_kW": energy_flow_raw,
                
            },

            "converted": {

                "temperature_C":
                    self.kelvin_to_celsius(
                        temperature_raw
                    ),

                "pressure_bar":
                    self.pascal_to_bar(
                        pressure_raw
                    ),

                "molar_flow_kmol_h":
                    self.mol_s_to_kmol_h(
                        molar_flow_raw
                    ),

                "mass_flow_kg_h":
                    float(mass_flow_raw) * 3600.0,

                "overall_molar_composition":
                    list(composition_raw),

                "mass_enthalpy_kJ_kg":
                    self.j_kg_to_kj_kg(
                        enthalpy_raw
                    ),

                "mass_entropy_kJ_kg_K":
                    float(entropy_raw) / 1000.0,

                "energy_flow_kW":
                    energy_flow_raw,
            },
        }

        # ================================================================
    # DISTILLATION COLUMN READ METHODS
    # ================================================================

    def read_column_number_of_stages(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "NumberOfStages"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'NumberOfStages' not found."
            )

        return prop.GetValue(column, None)


    def read_column_reflux_ratio(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "RefluxRatio"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'RefluxRatio' not found."
            )

        return prop.GetValue(column, None)


    def read_column_pressure_drop_raw(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "ColumnPressureDrop"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'ColumnPressureDrop' not found."
            )

        return prop.GetValue(column, None)


    def read_condenser_duty_raw(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "CondenserDuty"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'CondenserDuty' not found."
            )

        return prop.GetValue(column, None)


    def read_reboiler_duty_raw(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "ReboilerDuty"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'ReboilerDuty' not found."
            )

        return prop.GetValue(column, None)


    def read_condenser_type(self, tag="Column"):
        column = self.get_object(tag)

        prop = column.GetType().GetProperty(
            "CondenserType"
        )

        if prop is None:
            raise AttributeError(
                "Column property 'CondenserType' not found."
            )

        return str(
            prop.GetValue(column, None)
        )


    def read_feed_stage(
        self,
        feed_tag="Feed",
        column_tag="Column"
    ):
        column = self.get_object(column_tag)
        feed = self.get_object(feed_tag)

        return self.invoke_method(
            column,
            "GetStreamFeedStageIndex",
            feed
        )


    def read_column_streams(
        self,
        feed_tag="Feed",
        distillate_tag="3",
        bottoms_tag="4",
        column_tag="Column",
    ):
        """
        Read-only extraction of the complete current
        distillation-column state.

        Stream mapping:
            Feed       -> Feed
            Distillate -> 3
            Bottoms    -> 4

        No calculation or modification is performed.
        """

        feed = self.read_material_stream_state(
            feed_tag
        )

        distillate = self.read_material_stream_state(
            distillate_tag
        )

        bottoms = self.read_material_stream_state(
            bottoms_tag
        )

        column = {
            "number_of_stages":
                self.read_column_number_of_stages(
                    column_tag
                ),

            "feed_stage":
                self.read_feed_stage(
                    feed_tag,
                    column_tag
                ),

            "reflux_ratio":
                self.read_column_reflux_ratio(
                    column_tag
                ),

            "column_pressure_drop_Pa":
                self.read_column_pressure_drop_raw(
                    column_tag
                ),

            "condenser_duty_kW":
                self.read_condenser_duty_raw(
                    column_tag
                ),

            "reboiler_duty_kW":
                self.read_reboiler_duty_raw(
                    column_tag
                ),

            "condenser_type":
                self.read_condenser_type(
                    column_tag
                ),
        }

        return {
            "column": column,
            "feed": feed,
            "distillate": distillate,
            "bottoms": bottoms,
        }
    # ================================================================
    # Resource management
    # ================================================================

    def release(self):

        if self.automation is not None:

            try:
                self.automation.ReleaseResources()

            except Exception:
                pass

        self.flowsheet = None